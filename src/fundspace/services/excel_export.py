"""XLSX output for a single research snapshot and model selection."""
import io
import json
import re
from fundspace.storage import core
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment

def excel_text(value):
    """Replace XML-invalid characters for export only; keep original local data."""
    return re.sub(r'[^\x09\x0a\x0d\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]', '\ufffd', value)

def build(p, profile, snapshot, *, model, prepared_rows):
    if profile and model is None:
        model = core.active_model()
    s = core.state(p) if snapshot is None else snapshot
    w = Workbook()
    ws = w.active
    ws.title = 'Ergebnisse'
    written={}
    def add(sheet,values):
        # max_row scans the worksheet; track appended rows to avoid quadratic
        # export time while retaining explicit text cells (formula protection).
        row=written.get(sheet.title,0)+1
        for col,value in enumerate(values,1):
            c=sheet.cell(row=row,column=col,value=excel_text(value) if isinstance(value,str) else value)
            if isinstance(c.value,str): c.data_type='s'
        written[sheet.title]=row
    add(ws, core.HEADERS)
    if prepared_rows is None:
        prepared_rows = core.rows(s, profile, model=model)
    for row in prepared_rows:
        add(ws, row)
    for c in ws[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='24465A')
    for col,width in zip('ABCDEF',[38,25,24,85,32,85]): ws.column_dimensions[col].width=width
    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment=Alignment(vertical='top',wrap_text=True)
    params=core.parameters(p)
    status = s['status']
    counters = s.get('counters', {})
    limit = params.get('limit')
    total = params.get('estimated_total')
    partial = (status != 'Abgeschlossen' or bool(counters.get('review') or counters.get('missing'))
               or (limit is not None and total is not None and limit < total))
    m=w.create_sheet('Metadaten')
    add(m,['Status',s['status']])
    add(m,['Teilbestand', 'Ja' if partial else 'Nein (Auftrag abgeschlossen; keine Garantie der Registerabdeckung)'])
    add(m,['Parameter',json.dumps(params,ensure_ascii=False)])
    add(m,['Profil',profile.get('name','') if profile else ''])
    add(m,['Hinweis','LINDAS / Zefix: ohne Gewähr, nicht rechtsverbindlich. Manuelle Ergänzungen separat.'])
    add(m,['Export',core.now()])
    m.column_dimensions['B'].width=100
    d = w.create_sheet('Registerdaten')
    add(d, ['Kennung', 'Quelle', 'Abruf', 'Originaldaten', 'Manuelle Ergänzungen'])
    for key, record in s['records'].items():
        add(d, [key, record.get('source', ''), record.get('date', ''),
                json.dumps(record.get('raw', {}), ensure_ascii=False)[:32767],
                json.dumps(record.get('notes', []), ensure_ascii=False)[:32767]])
    o = w.create_sheet('Verarbeitungsjournal')
    add(o, ['Kennung', 'Ergebnis'])
    labels = {'downloaded': 'Neu gespeichert', 'reused': 'Lokal wiederverwendet',
              'not_matching': 'Nicht passend', 'missing': 'Nicht mehr verfügbar', 'review': 'Zu prüfen'}
    for key, outcome in s.get('outcomes', {}).items():
        add(o, [key, labels.get(outcome, outcome)])
    o.sheet_state='hidden'
    if profile:
        a_sheet=w.create_sheet('Bewertungen')
        add(a_sheet,['Kennung','Profil-ID','PDF-Version','Status','Begründung','Modell','Modell-Digest','Regelversion','Zeitpunkt','Grundlagenhash','Gültigkeit','KI-Diagnose','Weitere Abklärung','Anbieter','Profiltext-Prüfsumme'])
        for k,r in s['records'].items():
            failure = core.assessment_failure(r, profile, model=model)
            result = failure or r.get('assessments', {}).get(profile['id'])
            if not result:
                continue
            visible = core.assessment(r, profile, model=model)
            valid = visible['status'] in core.STATUSES
            if failure:
                validity, diagnosis = 'Fehlgeschlagen', failure['reason']
            elif valid:
                validity = 'Aktuell'
                diagnosis = json.dumps(result.get('diagnostics', {}), ensure_ascii=False)
            else:
                validity, diagnosis = 'Veraltet', None
            add(a_sheet, [
                k, profile['id'], result.get('version'), visible['status'], visible['reason'],
                result.get('model'), result.get('model_digest'), result.get('rules'),
                result.get('date'), result.get('basis'), validity, diagnosis,
                result.get('research_needed') if valid else None,
                result.get('provider', 'ollama'), result.get('excerpt_hash'),
            ])
        a_sheet.sheet_state='hidden'

    # Keep the scope and source visible even when technical sheets are hidden.
    info=w.create_sheet('Informationen',1)
    details = [
        ('Recherche','Information'),
        ('Status',status),
        ('Teilbestand','Ja' if partial else 'Nein – Auftrag abgeschlossen; Registerabdeckung nicht garantiert'),
        ('Gemeinden',', '.join(t['name'] for t in params.get('towns',[])) or 'Manuelle Liste'),
        ('Rechtsformen','Alle' if params.get('all_forms') else ', '.join((f.get('name') or {}).get('de') or str(f.get('uid','')) for f in params.get('forms',[]))),
        ('Downloadlimit',params.get('limit')),
        ('Gespeicherte Organisationen',len(s['records'])),
        ('Verarbeitet',s.get('processed',0)),
        ('Davon lokal wiederverwendet',s.get('counters',{}).get('reused',0)),
        ('Zu prüfen',s.get('counters',{}).get('review',0)),
        ('Vereinsprofil',profile.get('name','') if profile else 'Keines'),
        ('Bewertung','Qualitative Einschätzung der Kontaktpriorität; keine Förderzusage oder Erfolgswahrscheinlichkeit. Modell und Version im ausgeblendeten Blatt Bewertungen (falls Profil gewählt).'),
        ('Quelle','LINDAS (offene Zefix-Kerndaten) / ältere Zefix-Abrufe; ohne Gewähr, nicht rechtsverbindlich. Herkunft je Eintrag im Blatt Registerdaten.'),
        ('Export',core.now()),
        ('Technische Daten','Die Blätter Metadaten, Registerdaten und Verarbeitungsjournal können bei Bedarf in Excel eingeblendet werden.'),
    ]
    for line in details:
        add(info, line)
    info.column_dimensions['A'].width=30; info.column_dimensions['B'].width=100
    for c in info[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='24465A')
    for row in info.iter_rows():
        for c in row: c.alignment=Alignment(vertical='top',wrap_text=True)
    m.sheet_state='hidden'; d.sheet_state='hidden'
    b=io.BytesIO(); w.save(b); return b.getvalue()
