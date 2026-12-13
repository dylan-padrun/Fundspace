"""Fail any unintended real HTTP request in the offline test suite."""
import pytest
import requests

@pytest.fixture(autouse=True)
def no_live_http(monkeypatch):
    def blocked(*args, **kwargs):
        pytest.fail('Echte HTTP-Anfragen sind in Offline-Tests gesperrt.')
    monkeypatch.setattr(requests.sessions.Session, 'send', blocked)


@pytest.fixture(autouse=True)
def isolated_storage(tmp_path, monkeypatch, request):
    from fundspace.storage import core
    from fundspace.storage.migration import migrate
    monkeypatch.setattr(core,'ROOT',tmp_path)
    # File-specific historical fault tests retain the original write fixtures.
    # All other functional regressions run against the new active SQLite backend.
    legacy_names={
        'test_active_legacy_store_unaffected','test_unreachable_and_corrupt_config',
        'test_incremental_batch_replays_only_at_start','test_stale_incremental_write_never_overwrites',
        'test_durable_assessment_replayed_after_checkpoint_failure','test_partial_tail_not_extended_by_incremental_write',
        'test_missing_journal_does_not_overwrite_checkpoint','test_invalid_legacy_records_fail_closed',
        'test_legacy_batch_migrates_without_losing_other_records',
        'test_journal_replays_without_checkpoint','test_partial_tail_preserved','test_legacy_records_preserved',
        'test_corrupt_checkpoint_fails_closed','test_default_and_scoped_configuration',
        'test_corrupt_state_fails_closed','test_legacy_job_deadline_inherited','test_existing_invalid_protection_file_never_bypasses_gate'
    }
    if request.node.path.name=='test_migration.py': return
    if request.node.originalname in legacy_names or request.node.name in legacy_names:
        from legacy_support import enable
        enable(monkeypatch)
    else:
        migrate(tmp_path)
