"""Offline checks for the v2 contract, not semantic inference tests."""
import json
from fundspace.services import ai, assessment_rules
from fundspace.storage import core
from test_ai_quality import RECORD, PROFILE, INFO, mock_generate


def test_location_included_as_registered_seat(monkeypatch):
    calls=mock_generate(monkeypatch)
    for location in ('Fiktiver Sitz A', 'Fiktiver Sitz B'):
        ai.evaluate({**RECORD,'town':location},PROFILE,info=INFO)
    assert calls[0][2]['json']['prompt']!=calls[1][2]['json']['prompt']
    assert json.loads(calls[0][2]['json']['prompt'])['organisation']['town']=='Fiktiver Sitz A'
    assert 'geografische Förderbeschränkungen' in ai.SYSTEM


def test_full_purpose_and_profile_preserved(monkeypatch):
    calls=mock_generate(monkeypatch)
    purpose='Gesundheitsförderung; zusätzlich Unterstützung von Kulturprojekten. Keine Förderung ausserhalb der Schweiz.'
    ai.evaluate({**RECORD,'purpose':purpose},PROFILE,info=INFO)
    data=json.loads(calls[0][2]['json']['prompt'])
    assert data['organisation']['purpose']==purpose and data['verein']==PROFILE['text']
    assert 'alle Zweckalternativen' in ai.SYSTEM
    assert 'ohne Themenähnlichkeit oder bekannte Förderhistorie' in ai.SYSTEM


def test_old_qualitative_rule_stale_and_preserved(monkeypatch):
    mock_generate(monkeypatch)
    core.save(core.ROOT/'ai-model.json',INFO)
    record={**RECORD}
    old={'status':'Geeignet','reason':'Alte Einschätzung.','version':PROFILE['version'],'basis':core.basis(record),'rules':'fundraising-qualitative-v1'}
    record['assessments']={PROFILE['id']:old}
    assert core.assessment(record,PROFILE)['status']=='Bewertung veraltet'
    result=ai.evaluate(record,PROFILE,info=INFO)
    assert result['rules']==core.RULE_VERSION==assessment_rules.RULE_VERSION=='fundraising-qualitative-v3'
    core.store_assessment(record,PROFILE,result)
    assert record['assessment_history'][PROFILE['id']]==[old]
    assert core.assessment(record,PROFILE)==result
