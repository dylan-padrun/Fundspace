"""Offline synthetic analogues of the approved reference cases. No private source files committed."""
import io
import json
import pytest
from openpyxl import load_workbook
from fundspace.services import ai
from fundspace.storage import core
from test_ai_quality import RECORD, PROFILE, INFO, ANSWER, mock_generate, make_batch


def test_total_failure_exposes_both_attempts_in_export(tmp_path,monkeypatch):
    p,s,keys=make_batch(tmp_path,monkeypatch)
    mock_generate(monkeypatch,{'status':'Unbekannt','reason':'Test.','research_needed':None})
    assert ai.run_batch(p,s,keys,PROFILE,INFO)==3
    saved=core.state(p)
    reason=core.assessment_failure(saved['records'][keys[0]],PROFILE)['reason']
    assert 'Erstversuch' in reason and 'Korrektur' in reason and 'Bewertungskategorie' in reason
    w=load_workbook(io.BytesIO(core.export(p,PROFILE)))
    assert w['Ergebnisse'].max_column==6 and w['Bewertungen'].max_row==4
    assert w['Bewertungen']['L2'].value==reason
    assert w['Bewertungen']['K2'].value=='Fehlgeschlagen'
    assert w['Ergebnisse']['E2'].value=='Bewertung fehlgeschlagen'
    assert 'Erstversuch' not in w['Ergebnisse']['F2'].value


@pytest.mark.parametrize('purpose,status,reason',[
    ('Teilnahme an Glücksspielen, insbesondere an Sportwetten.','Nicht geeignet','Sportwetten widersprechen der Ethikregel.'),
    ('Teilnahme an Glücksspielen, insbesondere am Casinospiel.','Nicht geeignet','Glücksspiel widerspricht der Ethikregel.'),
    ('Unterstützung von Initiativen im Bereich Kultur, Bildung, Gesundheit.','Geeignet','Die Unterstützung von Kultur- und Bildungsinitiativen passt zum Vereinsauftrag.'),
    ('Teilnahme an kulturellen Veranstaltungen und Integration von Minderheiten.','Geeignet','Kulturelle Aktivitäten bieten Ansatzpunkte für eine Zusammenarbeit.'),
    ('Medizinische Akkreditierung und Schulung von Rettungsorganisationen.','Nicht geeignet','Die Tätigkeit konzentriert sich auf medizinische Akkreditierung.'),
    ('Medizinische Versorgung von Patienten und klinische Forschung.','Nicht geeignet','Der medizinische Schwerpunkt bietet kaum Anknüpfungspunkte.'),
    ('Finanzierung und Förderung von Schulung und Bildung im Bereich Blockchain.','Nicht geeignet','Der Bildungszweck ist auf Blockchain spezialisiert.'),
    ('Förderung und Bekanntmachung von smarten Lösungen im Bezirk.','Weitere Abklärung erforderlich','Die mögliche Unterstützung von Kinderkultur ist anhand des Zwecks unklar.'),
])
def test_eight_reference_scenarios(monkeypatch,purpose,status,reason):
    # These are predetermined model replies, not a test of semantic inference.
    # The model now interprets broad ethical and purpose constraints.
    code=next(k for k,v in ai.rules.STATUS_CODES.items() if v==status)
    calls=mock_generate(monkeypatch,{'status':code,'reason':reason,'research_needed':'Externe Unterstützung abklären.' if code=='needs_review' else None})
    result=ai.evaluate({**RECORD,'purpose':purpose,'town':'Freienbach (SZ)','form':'Verein'},PROFILE,info=INFO)
    assert result['status']==status
    assert not ({'score','criteria','organisation_quote','profile_quote'} & result.keys())
    assert len(calls)==1 and result['reason']==reason


@pytest.mark.parametrize('form,purpose,reason',[('Stiftung','Förderung von Kulturprojekten.','Der Förderzweck passt zur Kulturvermittlung.'),('AG','Buchhandel für Kinder und Familien.','Der Buchhandel erreicht eine passende Zielgruppe.'),('Genossenschaft','Förderung der lokalen Gemeinschaft.','Der gesellschaftliche Auftrag bietet einen Ansatzpunkt.'),('Öffentliche Institution','Förderung lokaler Kulturangebote.','Der Förderauftrag ist grundsätzlich passend.')])
def test_donor_types(monkeypatch,form,purpose,reason):
    calls=mock_generate(monkeypatch,{'status':'suitable','research_needed':None,'reason':reason})
    a=ai.evaluate({**RECORD,'form':form,'purpose':purpose},PROFILE,info=INFO)
    assert a['status']=='Geeignet' and json.loads(calls[0][2]['json']['prompt'])['organisation']['form']==form


def test_two_sentences_and_abbreviations():
    a=ai.validate({'status':'suitable','research_needed':None,'reason':'Die Tätigkeit betrifft z. B. Kinderbücher. Das bietet einen Ansatzpunkt.'})
    assert a['reason'].endswith('Ansatzpunkt.')
    assert ai.validate({'status':'unsuitable','research_needed':None,'reason':'Kein erkennbarer Bezug'})['reason']=='Kein erkennbarer Bezug.'


def test_prompt_distinguishes_unknown_and_negative():
    assert 'entscheidungsrelevant' in ai.SYSTEM
    assert 'Förderhistorie allein sind kein Ausschluss' in ai.SYSTEM
    assert 'Sitz allein belegt weder' in ai.SYSTEM
    assert set(ai.SCHEMA['properties'])=={'status','reason','research_needed'}


def test_status_order_and_legacy_metadata(tmp_path,monkeypatch):
    monkeypatch.setattr(core,'ROOT',tmp_path)
    p=core.new_job({'manual':True})
    for name in ('Z','A','C','D','E','F'):
        core.manual(p,name,'Verein','Jona','Zweck','Test')
    s=core.state(p); by_name={r['name']:r for r in s['records'].values()}
    for name,status in [('Z','Geeignet'),('A','Weitere Abklärung erforderlich'),('C','Nicht geeignet')]:
        r=by_name[name]
        core.store_assessment(r,PROFILE,dict(status=status,reason='Beispiel.',research_needed='Förderung klären.' if status=='Weitere Abklärung erforderlich' else None,version=PROFILE['version'],basis=core.basis(r),rules=core.RULE_VERSION))
    r=by_name['F']; r['assessments']={'p':dict(status='Bewertet',score=99,reason='Alter Beleg',organisation_quote='Zitat',version=PROFILE['version'],basis=core.basis(r),rules='fundraising-contact-v3-experimental')}
    core.store_assessment_failure(by_name['E'],PROFILE,'Testfehler')
    assert [r[4] for r in core.rows(s,PROFILE)]==list(ai.rules.STATUS_ORDER)
    w=load_workbook(io.BytesIO(core.export(p,PROFILE,snapshot=s)))
    assert [c.value for c in w['Bewertungen'][1]]==['Kennung','Profil-ID','PDF-Version','Status','Begründung','Modell','Modell-Digest','Regelversion','Zeitpunkt','Grundlagenhash','Gültigkeit','KI-Diagnose','Weitere Abklärung','Anbieter','Profiltext-Prüfsumme']
    assert all(c.data_type=='s' for c in w['Ergebnisse']['E'][1:])
    assert not any(c.value in ('Alter Beleg','Zitat',99) for sheet in (w['Ergebnisse'],w['Bewertungen']) for row in sheet for c in row)
    assert by_name['F']['assessments']['p']['score']==99
    assert all(row[4]=='Nicht bewertet' for row in core.rows(s))
