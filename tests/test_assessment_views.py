"""Assessment selection and summary helpers shared by the API and React client."""
import pytest

from fundspace.services.views import assessment
from fundspace.storage import core

P = {'id': 'p', 'name': 'Testverein', 'version': 'v1'}
Q = {'id': 'q', 'name': 'Anderer Verein', 'version': 'v1'}


def _assessment(record, profile, status):
    return {
        'version': profile['version'], 'basis': core.basis(record),
        'rules': core.RULE_VERSION, 'status': status,
        'research_needed': 'Förderung klären.' if status == 'Weitere Abklärung erforderlich' else None,
    }


def test_profile_specific_scopes_and_counts():
    records = {key: {'name': key} for key in ('suitable', 'excluded', 'review', 'stale', 'failed', 'open')}
    for key, status in [('suitable', 'Geeignet'), ('excluded', 'Nicht geeignet'),
                        ('review', 'Weitere Abklärung erforderlich'), ('stale', 'Geeignet')]:
        core.store_assessment(records[key], P, _assessment(records[key], P, status))
    records['stale']['assessments']['p']['version'] = 'old'
    core.store_assessment_failure(records['failed'], P, 'Testfehler')
    snapshot = {'records': records}

    assert assessment.keys(snapshot, P, assessment.MODES[0]) == list(records)
    assert assessment.keys(snapshot, P, assessment.MODES[1]) == ['open']
    assert assessment.keys(snapshot, P, assessment.MODES[2]) == ['stale']
    assert assessment.keys(snapshot, P, assessment.MODES[3]) == ['failed']
    assert assessment.keys(snapshot, Q, assessment.MODES[3]) == []
    assert assessment.counts(snapshot, P) == {
        'suitable': 1, 'excluded': 1, 'review': 1, 'stale': 1, 'failed': 1, 'unrated': 1,
    }
    assert assessment.counts(snapshot, Q)['unrated'] == 6
    with pytest.raises(ValueError):
        assessment.keys(snapshot, P, 'wrong')


@pytest.mark.parametrize('size', [1000, 10000, 50000])
def test_model_reads_are_constant_for_large_lists(monkeypatch, size):
    record = {'name': 'Test'}
    record['assessments'] = {'p': _assessment(record, P, 'Geeignet')}
    record['assessment_history'] = {'p': [dict(record['assessments']['p'], rules='old')]}
    snapshot = {'records': dict.fromkeys(range(size), record)}
    reads = []
    original = core.selected_model

    def counted():
        reads.append(None)
        return original()

    monkeypatch.setattr(core, 'selected_model', counted)
    assert len(core.rows(snapshot, P)) == size
    assert assessment.counts(snapshot, P)['suitable'] == size
    assert not assessment.keys(snapshot, P, assessment.MODES[2])
    assert len(reads) == 3
