"""Offline synthetic benchmark; run with PYTHONPATH=src, no private data or HTTP."""
import io
import json
import time
import tempfile
import sys
from pathlib import Path
import requests
from openpyxl import load_workbook
from fundspace.storage import core
from fundspace.services import ai
from fundspace.services.views import assessment as assessment_view


def blocked(*args, **kwargs):
    raise RuntimeError('Real HTTP prohibited in benchmark')


def run(n):
    with tempfile.TemporaryDirectory() as d:
        core.ROOT = Path(d)
        from fundspace.storage.migration import migrate
        migrate(core.ROOT)
        info = {'name': core.DEFAULT_MODEL, 'digest': 'synthetic'}
        profile = {'id': 'test', 'name': 'Testverein', 'version': '1', 'text': 'Kulturelle Bildung für Kinder.'}
        core.save(core.ROOT/'ai-model.json', info)
        p = core.new_job({'manual': True})
        s = core.state(p)
        s['records'] = {str(i): {'name': f'Testorganisation {i:05d}', 'form': 'AG', 'town': 'Test', 'purpose': 'Buchhandel und Kulturvermittlung. '*4, 'source': 'Manuell: Test', 'date': '2026-01-01', 'raw': {'test': 'synthetic'}} for i in range(n)}
        core.persist(p, s)
        core.begin_journal(p, s)
        t = time.perf_counter(); s = core.state(p); read = time.perf_counter()-t
        t = time.perf_counter(); fails = ai.run_batch(p, s, list(s['records']), profile, info); batch = time.perf_counter()-t
        t = time.perf_counter(); fresh = core.state(p); replay = time.perf_counter()-t
        t = time.perf_counter(); rows = core.rows(fresh, profile); counts = assessment_view.counts(fresh, profile); found = [r for r in rows if '00001' in r[0]]; table = time.perf_counter()-t
        t = time.perf_counter(); data = core.export(p, profile, snapshot=fresh); export = time.perf_counter()-t
        w = load_workbook(io.BytesIO(data), read_only=True)
        assert w['Ergebnisse'].max_row == n+1 and w['Ergebnisse'].max_column == 6 and w['Bewertungen'].max_row == n+1
        w.close()
        assert not fails and counts['suitable'] == n and len(found) == 1 and len(fresh['records']) == n
        result = dict(n=n, load=round(read,3), batch=round(batch,3), replay=round(replay,3), table=round(table,3), export=round(export,3), xlsx_kib=round(len(data)/1024))
        try:
            import resource
            result['process_peak_rss_mib'] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(1024**2 if sys.platform=='darwin' else 1024),1)
        except ImportError:
            pass
        print(json.dumps(result), flush=True)


if __name__ == '__main__':
    requests.sessions.Session.send = blocked
    def fake_request(method,path,**kwargs):
        if path=='tags': return {'models':[{'name':core.DEFAULT_MODEL,'digest':'synthetic','size':100}]}
        if path=='show': return {'capabilities':['completion']}
        if path=='generate': return {'done': True, 'response': json.dumps({'status': 'suitable', 'research_needed': None, 'reason': 'Der Buchhandel bietet einen plausiblen Sponsoringansatz.'})}
        raise AssertionError('Unexpected mock endpoint')
    ai._request = fake_request
    for size in map(int, sys.argv[1:] or ['100','1000','5000','10000']):
        run(size)
