"""Explicit, read-only live check of v0.8.0: at most 3 candidates per municipality."""
import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

TOWNS = ((3340, 'Rapperswil-Jona'), (3342, 'Eschenbach SG'))


def run(sources, pause=time.sleep):
    report = {'started_at': datetime.now(timezone.utc).isoformat(),
              'source': sources.SPARQL, 'limit_per_municipality': 3, 'municipalities': []}
    for bfs, name in TOWNS:
        town = {'bfsId': bfs, 'name': name, 'canton': 'SG'}
        result = {'bfs': bfs, 'name': name, 'count': None, 'candidates': [], 'records': [], 'errors': []}
        report['municipalities'].append(result)
        try:
            result['count'] = sources.count([town])
            pause(1)
            if result['count']:
                uris = sources.candidates(town, limit=3)
                if len(uris) > 3 or len(set(uris)) != len(uris):
                    raise ValueError('Candidate limit or uniqueness violated')
                result['candidates'] = uris
                for uri in uris:
                    pause(1)
                    raw = sources.public_detail(uri)
                    normalized = sources.normalize(raw, town, uri, None)
                    result['records'].append({'uri': uri, 'raw': raw,
                        'quality': {'accepted': normalized is not None,
                                    'name_present': bool(raw and str(raw.get('name') or '').strip()),
                                    'purpose_present': bool(raw and str(raw.get('purpose') or '').strip()),
                                    'uid_present': bool(raw and raw.get('uid')),
                                    'municipality_matches': bool(raw and raw.get('legalSeatId') == bfs),
                                    'legal_form_code': (raw or {}).get('legalForm', {}).get('uid')}})
        except Exception as exc:
            result['errors'].append({'type': type(exc).__name__, 'message': str(exc)})
            # No automated retries; stop on service throttling/overload for both towns.
            response = getattr(exc, 'response', None)
            if response is not None and response.status_code in (429, 503):
                report['stopped_on_service_limit'] = True
                break
        finally:
            pause(1)
    report['finished_at'] = datetime.now(timezone.utc).isoformat()
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', action='store_true', help='Explicitly initiate bounded public LINDAS requests')
    parser.add_argument('--output', type=Path, default=Path('LINDAS_Live_Pruefung.json'))
    args = parser.parse_args()
    if not args.live:
        parser.error('No requests sent. Use --live to start the limited test.')
    here = Path(__file__).resolve().parent
    root = next((p for p in (here, here.parent, Path.cwd()) if (p/'src'/'fundspace'/'services'/'sources.py').is_file()), None)
    if root is None:
        parser.error('Put this script in the extracted Fundspace v0.8.0 folder.')
    sys.path.insert(0, str(root/'src'))
    from fundspace.services import sources
    if args.output.exists():
        parser.error('Output already exists. Choose another --output path.')
    report = run(sources)
    with args.output.open('x', encoding='utf-8') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
    print('Report:', args.output.resolve())
    for r in report['municipalities']:
        print(r['name'], 'count:', r['count'], 'records:', len(r['records']), 'errors:', len(r['errors']))
    return 1 if any(r['errors'] for r in report['municipalities']) else 0


if __name__ == '__main__':
    sys.exit(main())
