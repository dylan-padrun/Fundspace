"""SQLite repository for Fundspace; no implicit initialization.

Each repository operation owns a short-lived connection. Writes are atomic;
research snapshots retain their original per-research identity and evidence.
No network, migration or database creation at import time.
"""
from contextlib import contextmanager
import json
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from fundspace.platform_support import private_dir, private_file

SCHEMA_VERSION = 2
APPLICATION_ID = 0x46535043  # FSPC
DATABASE_NAME = 'fundspace.db'
SCHEMA = '''
CREATE TABLE organizations (
    record_key TEXT PRIMARY KEY NOT NULL
);
CREATE TABLE researches (
    id TEXT PRIMARY KEY NOT NULL,
    parameters TEXT NOT NULL,
    state TEXT NOT NULL,
    revision INTEGER NOT NULL DEFAULT 0 CHECK(revision >= 0),
    created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE research_results (
    research_id TEXT NOT NULL REFERENCES researches(id) ON DELETE CASCADE,
    record_key TEXT NOT NULL REFERENCES organizations(record_key),
    position INTEGER NOT NULL CHECK(position >= 0),
    name TEXT, legal_form TEXT, town TEXT,
    evidence TEXT NOT NULL,
    PRIMARY KEY(research_id, record_key),
    UNIQUE(research_id, position)
);
CREATE INDEX result_name ON research_results(research_id, name);
CREATE INDEX result_organization ON research_results(record_key);
CREATE TABLE research_outcomes (
    research_id TEXT NOT NULL REFERENCES researches(id) ON DELETE CASCADE,
    record_key TEXT NOT NULL REFERENCES organizations(record_key),
    position INTEGER NOT NULL CHECK(position >= 0),
    outcome TEXT NOT NULL,
    PRIMARY KEY(research_id, record_key),
    UNIQUE(research_id, position)
);
CREATE TABLE research_progress (
    research_id TEXT NOT NULL REFERENCES researches(id) ON DELETE CASCADE,
    town_key TEXT NOT NULL,
    position INTEGER NOT NULL CHECK(position >= 0),
    payload TEXT NOT NULL,
    PRIMARY KEY(research_id, town_key),
    UNIQUE(research_id, position)
);
CREATE TABLE club_profiles (
    id TEXT PRIMARY KEY NOT NULL,
    current_version TEXT,
    position INTEGER,
    FOREIGN KEY(id, current_version) REFERENCES club_profile_versions(profile_id, version)
);
CREATE TABLE club_profile_versions (
    profile_id TEXT NOT NULL REFERENCES club_profiles(id),
    version TEXT NOT NULL,
    payload TEXT,
    PRIMARY KEY(profile_id, version)
);
CREATE TABLE ai_models (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    digest TEXT
);
CREATE UNIQUE INDEX model_digest ON ai_models(name, digest) WHERE digest IS NOT NULL;
CREATE UNIQUE INDEX model_without_digest ON ai_models(name) WHERE digest IS NULL;
CREATE TABLE assessments (
    research_id TEXT NOT NULL,
    record_key TEXT NOT NULL,
    profile_id TEXT NOT NULL REFERENCES club_profiles(id),
    profile_version TEXT,
    kind TEXT NOT NULL CHECK(kind IN ('current','failure','history')),
    ordinal INTEGER NOT NULL CHECK(ordinal >= 0),
    model_id INTEGER REFERENCES ai_models(id),
    payload TEXT NOT NULL,
    PRIMARY KEY(research_id, record_key, profile_id, kind, ordinal),
    FOREIGN KEY(research_id, record_key) REFERENCES research_results(research_id, record_key) ON DELETE CASCADE,
    FOREIGN KEY(profile_id, profile_version) REFERENCES club_profile_versions(profile_id, version),
    CHECK(kind = 'history' OR ordinal = 0)
);
CREATE INDEX assessment_profile ON assessments(profile_id, profile_version);
CREATE VIEW assessment_history AS SELECT * FROM assessments WHERE kind = 'history';
CREATE TABLE settings (
    key TEXT PRIMARY KEY NOT NULL CHECK(key IN ('user','catalogs','connection-status','ai-model')),
    payload TEXT NOT NULL
);
CREATE TABLE register_cache (
    record_key TEXT PRIMARY KEY NOT NULL REFERENCES organizations(record_key),
    fetched_at TEXT NOT NULL,
    payload TEXT NOT NULL
);
CREATE TABLE migration_info (
    singleton INTEGER PRIMARY KEY CHECK(singleton = 1),
    payload TEXT NOT NULL
);
CREATE TABLE request_state (
    singleton INTEGER PRIMARY KEY CHECK(singleton = 1),
    payload TEXT NOT NULL
);
'''
ASSESSMENT_FIELDS = {'assessments':'current', 'assessment_failures':'failure', 'assessment_history':'history'}
CACHE_FIELDS = frozenset(('ehraid','legalSeatId','legalForm','name','purpose','uid','status','source','uri'))

class StorageError(ValueError):
    """Incompatible or inconsistent database state."""


class ProfileUpdateConflict(StorageError):
    """Profile changed since selection."""


_UNSET = object()

class ProfileVersionConflict(StorageError):
    """An existing profile version has a different text."""


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(',', ':'))


def _invalid_constant(value):
    raise ValueError('Ungültige JSON-Konstante.')


def decode(value):
    try:
        return json.loads(value, parse_constant=_invalid_constant)
    except (ValueError, TypeError, RecursionError):
        raise StorageError('Ungültige JSON-Nutzlast in der lokalen Datenbank.') from None


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def identifier(value):
    if not isinstance(value, str) or not value:
        raise StorageError('Ungültige Datenkennung.')
    return value


class SQLiteStore:
    """Explicitly initialized repository; callers supply the local database path."""
    def __init__(self, path):
        self.path = Path(path).absolute()

    @contextmanager
    def _connection(self, create=False):
        if create:
            private_dir(self.path.parent)
            private_file(self.path, create=True)
        else:
            if self.path.exists() or self.path.is_symlink(): private_file(self.path)
        # mode=rw prevents accidental creation when a live database is missing.
        mode = 'rwc' if create else 'rw'
        conn = sqlite3.connect(self.path.as_uri() + '?mode=' + mode, uri=True, timeout=5, isolation_level=None)
        try:
            conn.row_factory = sqlite3.Row
            conn.execute('PRAGMA foreign_keys = ON')
            conn.execute('PRAGMA synchronous = FULL')
            yield conn
        finally:
            conn.close()

    @staticmethod
    def _check_schema(conn):
        if (conn.execute('PRAGMA application_id').fetchone()[0] != APPLICATION_ID or
                conn.execute('PRAGMA user_version').fetchone()[0] != SCHEMA_VERSION):
            raise StorageError('Unbekanntes oder nicht unterstütztes Fundspace-Datenbankschema.')

    def initialize(self):
        """Create an empty schema or verify an existing one; never downgrade it."""
        with self._connection(create=True) as conn:
            conn.execute('BEGIN IMMEDIATE')
            try:
                version = conn.execute('PRAGMA user_version').fetchone()[0]
                app = conn.execute('PRAGMA application_id').fetchone()[0]
                objects = conn.execute("SELECT name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchall()
                if version or app or objects:
                    self._check_schema(conn)
                else:
                    # executescript would implicitly commit; individual statements keep DDL atomic.
                    for statement in SCHEMA.split(';'):
                        if statement.strip():
                            conn.execute(statement)
                    conn.execute(f'PRAGMA application_id = {APPLICATION_ID}')
                    conn.execute(f'PRAGMA user_version = {SCHEMA_VERSION}')
                conn.commit()
            except BaseException:
                conn.rollback()
                raise

    @contextmanager
    def transaction(self, write=False):
        with self._connection() as conn:
            conn.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
            try:
                self._check_schema(conn)
                yield conn
                conn.commit()
            except BaseException:
                conn.rollback()
                raise

    def integrity_check(self):
        with self.transaction() as conn:
            structural = [row[0] for row in conn.execute('PRAGMA integrity_check')]
            foreign_keys = [tuple(row) for row in conn.execute('PRAGMA foreign_key_check')]
            if structural != ['ok'] or foreign_keys:
                return structural, foreign_keys
            logical = self._payload_errors(conn)
            return logical or structural, foreign_keys

    @staticmethod
    def _payload_errors(conn):
        # All JSON columns, including historical assessments and inactive cache entries.
        # Only check the known container contract, not the evolving historical content.
        checks = (
            ('researches.parameters', 'SELECT parameters FROM researches', lambda row, v: isinstance(v, dict)),
            ('researches.state', 'SELECT state FROM researches', lambda row, v: isinstance(v, dict) and isinstance(v.get('status'), str) and all(isinstance(v.get(k, {}), dict) for k in ('outcomes', 'progress'))),
            ('research_results.evidence', 'SELECT evidence FROM research_results', lambda row, v: isinstance(v, dict) and all(isinstance(v.get(k, {}), dict) for k in ASSESSMENT_FIELDS)),
            ('research_progress.payload', 'SELECT payload FROM research_progress', lambda row, v: isinstance(v, dict)),
            ('assessments.payload', 'SELECT payload FROM assessments', lambda row, v: isinstance(v, dict)),
            ('club_profile_versions.payload', 'SELECT payload,profile_id,version FROM club_profile_versions WHERE payload IS NOT NULL', lambda row, v: isinstance(v, dict) and v.get('id') == row['profile_id'] and v.get('version') == row['version'] and isinstance(v.get('text'), str) and isinstance(v.get('name'), str)),
            ('settings.payload', 'SELECT payload,key FROM settings', lambda row, v: isinstance(v, str if row['key'] == 'user' else dict)),
            ('register_cache.payload', 'SELECT payload FROM register_cache', lambda row, v: isinstance(v, dict)),
            ('request_state.payload', 'SELECT payload FROM request_state', lambda row, v: isinstance(v, dict)),
            ('migration_info.payload', 'SELECT payload FROM migration_info', lambda row, v: isinstance(v, dict)),
        )
        if SQLiteStore._has_ai_options(conn):
            checks += (('ai_options.payload', 'SELECT payload,key FROM ai_options',
                        lambda row, value: SQLiteStore._valid_ai_option(row['key'], value)),)
        errors = []
        for label, sql, valid in checks:
            for row in conn.execute(sql):
                try:
                    value = decode(row[0])
                    if valid(row, value):
                        continue
                except StorageError:
                    pass
                # Report only the static column name, never any private content or identifier.
                errors.append(f'Ungültige JSON-Nutzlast: {label}.')
                break
        if conn.execute('SELECT 1 FROM club_profiles p JOIN club_profile_versions v ON v.profile_id=p.id AND v.version=p.current_version WHERE v.payload IS NULL LIMIT 1').fetchone():
            errors.append('Aktive Profilversion ohne Nutzlast.')
        return errors

    @staticmethod
    def _organization(conn, key):
        conn.execute('INSERT OR IGNORE INTO organizations(record_key) VALUES (?)', (identifier(key),))

    @staticmethod
    def _profile_version(conn, profile_id, version):
        conn.execute('INSERT OR IGNORE INTO club_profiles(id) VALUES (?)', (identifier(profile_id),))
        if version is not None:
            conn.execute('INSERT OR IGNORE INTO club_profile_versions(profile_id,version) VALUES (?,?)',
                         (profile_id, identifier(version)))

    @staticmethod
    def _model(conn, name, digest):
        identifier(name)
        if digest is not None:
            identifier(digest)
        conn.execute('INSERT OR IGNORE INTO ai_models(name,digest) VALUES (?,?)', (name, digest))
        return conn.execute('SELECT id FROM ai_models WHERE name=? AND digest IS ?', (name,digest)).fetchone()[0]

    def _write_record(self, conn, research_id, key, position, record):
        self._organization(conn, key)
        if not isinstance(record, dict):
            raise StorageError('Ungültiger Organisationsdatensatz.')
        evidence = dict(record)
        for field in ASSESSMENT_FIELDS:
            if field in evidence:
                if not isinstance(evidence[field], dict):
                    raise StorageError('Ungültige Bewertungshistorie.')
                # Keep field presence, including empty dictionaries and empty history lists.
                evidence[field] = {k:[] for k,v in evidence[field].items() if field == 'assessment_history' and v == []}
        conn.execute('INSERT INTO research_results VALUES (?,?,?,?,?,?,?)',
                     (research_id,key,position,record.get('name'),record.get('form'),record.get('town'),encode(evidence)))
        for field, kind in ASSESSMENT_FIELDS.items():
            for profile_id, value in record.get(field, {}).items():
                self._profile_version(conn, profile_id, None)
                values = value if kind == 'history' else [value]
                if not isinstance(values, list):
                    raise StorageError('Ungültige Bewertungshistorie.')
                for ordinal, result in enumerate(values):
                    if not isinstance(result, dict):
                        raise StorageError('Ungültige Bewertung.')
                    version = result.get('version')
                    self._profile_version(conn, profile_id, version)
                    model_id = self._model(conn, result['model'], result.get('model_digest')) if result.get('model') else None
                    conn.execute('INSERT INTO assessments VALUES (?,?,?,?,?,?,?,?)',
                                 (research_id,key,profile_id,version,kind,ordinal,model_id,encode(result)))

    def create_research(self, research_id, parameters, state, *, created_at=None, updated_at=None):
        """Store a complete research snapshot; duplicates are rejected, not overwritten."""
        with self.transaction(write=True) as conn:
            created_at = created_at or timestamp()
            conn.execute('INSERT INTO researches(id,parameters,state,created_at,updated_at) VALUES (?,?,?,?,?)',
                         (identifier(research_id),encode(parameters),'{}',created_at,updated_at or created_at))
            self._write_snapshot(conn,research_id,state)
        return 0

    def _write_snapshot(self, conn, research_id, state):
        if not isinstance(state,dict) or not isinstance(state.get('records'),dict) or not isinstance(state.get('status'),str):
            raise StorageError('Ungültiger Arbeitsstand.')
        meta = dict(state)
        records = meta.pop('records')
        for table, field in (('research_outcomes','outcomes'),('research_progress','progress')):
            conn.execute(f'DELETE FROM {table} WHERE research_id=?',(research_id,))
            if field not in state:
                continue
            values = state[field]
            if not isinstance(values, dict):
                raise StorageError('Ungültiger Recherchefortschritt.')
            meta[field] = {}
            for pos,(key,value) in enumerate(values.items()):
                identifier(key)
                if field == 'outcomes':
                    self._organization(conn,key)
                    if not isinstance(value,str):
                        raise StorageError('Ungültiges Verarbeitungsergebnis.')
                    conn.execute('INSERT INTO research_outcomes VALUES (?,?,?,?)',(research_id,key,pos,value))
                else:
                    conn.execute('INSERT INTO research_progress VALUES (?,?,?,?)',(research_id,key,pos,encode(value)))
        conn.execute('DELETE FROM research_results WHERE research_id=?',(research_id,))
        for pos,(key,record) in enumerate(records.items()):
            self._write_record(conn,research_id,key,pos,record)
        conn.execute('UPDATE researches SET state=? WHERE id=?',(encode(meta),research_id))

    def replace_research(self, research_id, state, *, expected_revision):
        """Atomic snapshot update; stale writers cannot overwrite newer data."""
        with self.transaction(write=True) as conn:
            updated = conn.execute('UPDATE researches SET revision=revision+1,updated_at=? WHERE id=? AND revision=?',
                                   (timestamp(),research_id,expected_revision))
            if updated.rowcount != 1:
                raise StorageError('Arbeitsstand wurde gleichzeitig geändert oder fehlt.')
            self._write_snapshot(conn,research_id,state)
        return expected_revision + 1

    def revision(self, research_id):
        with self.transaction() as conn:
            row=conn.execute('SELECT revision FROM researches WHERE id=?',(research_id,)).fetchone()
            if row is None: raise KeyError(research_id)
            return row[0]

    def parameters(self, research_id):
        with self.transaction() as conn:
            row=conn.execute('SELECT parameters FROM researches WHERE id=?',(research_id,)).fetchone()
            if row is None: raise KeyError(research_id)
            return decode(row[0])

    def set_research_archived(self, research_id, archived):
        with self.transaction(write=True) as conn:
            row = conn.execute('SELECT parameters FROM researches WHERE id=?', (research_id,)).fetchone()
            if row is None:
                raise KeyError(research_id)
            parameters = decode(row[0])
            if archived:
                parameters['archived'] = True
            else:
                parameters.pop('archived', None)
            conn.execute('UPDATE researches SET parameters=? WHERE id=?',
                         (encode(parameters), research_id))

    def created_at(self, research_id):
        with self.transaction() as conn:
            row=conn.execute('SELECT created_at FROM researches WHERE id=?',(research_id,)).fetchone()
            if row is None: raise KeyError(research_id)
            return row[0]

    def research_summaries(self):
        """Count stored results without loading evidence or assessment histories."""
        with self.transaction() as conn:
            rows = conn.execute("""
                SELECT r.id, r.parameters, r.created_at, r.state,
                       (SELECT count(*) FROM research_results
                        WHERE research_id = r.id) AS stored
                FROM researches r ORDER BY r.updated_at DESC, r.id
            """)
            result = []
            for row in rows:
                try:
                    params = decode(row['parameters'])
                    state = decode(row['state'])
                    status = state['status']
                    if not isinstance(params, dict) or not isinstance(status, str):
                        raise StorageError('Ungültige Recherche.')
                except (StorageError, TypeError, KeyError):
                    params, state = None, None
                result.append((row['id'], params, row['created_at'], state, row['stored']))
            return result

    def research_overview(self, research_id):
        """Read parameters and progress metadata without loading organization evidence."""
        with self.transaction() as conn:
            row = conn.execute("SELECT parameters,state,created_at,revision FROM researches WHERE id=?", (research_id,)).fetchone()
            if row is None:
                raise KeyError(research_id)
            params = decode(row['parameters'])
            state = decode(row['state'])
            state['progress'] = {r['town_key']:decode(r['payload']) for r in conn.execute(
                'SELECT town_key,payload FROM research_progress WHERE research_id=? ORDER BY position', (research_id,))}
            saved = conn.execute('SELECT count(*) FROM research_results WHERE research_id=?', (research_id,)).fetchone()[0]
            return params, state, row['created_at'], saved, row['revision']

    def recent_research_ids(self):
        with self.transaction() as conn:
            return [r[0] for r in conn.execute('SELECT id FROM researches ORDER BY updated_at DESC,id')]

    def write_increment(self, research_id, state, *, expected_revision, record_key=None,
                        record=None, outcome_key=None, outcome=None):
        """Commit the changed result, assessment, outcome and progress atomically.

        Neither the unchanged records nor the full outcomes list are read/written.
        A stale revision aborts the entire transaction.
        """
        if not isinstance(state.get('status'),str): raise StorageError('Ungültiger Arbeitsstand.')
        meta={k:v for k,v in state.items() if k not in ('records','outcomes','progress')}
        for field in ('outcomes','progress'):
            if field in state: meta[field]={}
        with self.transaction(write=True) as conn:
            updated=conn.execute('UPDATE researches SET revision=revision+1,state=?,updated_at=? WHERE id=? AND revision=?',
                                 (encode(meta),timestamp(),research_id,expected_revision))
            if updated.rowcount!=1: raise StorageError('Arbeitsstand wurde gleichzeitig geändert oder fehlt.')
            if record_key is not None:
                row=conn.execute('SELECT position FROM research_results WHERE research_id=? AND record_key=?',(research_id,record_key)).fetchone()
                position=row[0] if row else conn.execute('SELECT COALESCE(MAX(position),-1)+1 FROM research_results WHERE research_id=?',(research_id,)).fetchone()[0]
                conn.execute('DELETE FROM research_results WHERE research_id=? AND record_key=?',(research_id,record_key))
                self._write_record(conn,research_id,record_key,position,record)
            if outcome_key is not None:
                self._organization(conn,outcome_key)
                if not isinstance(outcome,str): raise StorageError('Ungültiges Verarbeitungsergebnis.')
                position=conn.execute('SELECT COALESCE(MAX(position),-1)+1 FROM research_outcomes WHERE research_id=?',(research_id,)).fetchone()[0]
                conn.execute('INSERT INTO research_outcomes VALUES (?,?,?,?) ON CONFLICT(research_id,record_key) DO UPDATE SET outcome=excluded.outcome',
                             (research_id,outcome_key,position,outcome))
            if 'progress' in state:
                conn.execute('DELETE FROM research_progress WHERE research_id=?',(research_id,))
                for pos,(key,value) in enumerate(state['progress'].items()):
                    conn.execute('INSERT INTO research_progress VALUES (?,?,?,?)',(research_id,identifier(key),pos,encode(value)))
        return expected_revision+1

    def save_migration_info(self, info):
        with self.transaction(write=True) as conn:
            conn.execute('INSERT INTO migration_info VALUES (1,?)',(encode(info),))

    def migration_info(self):
        with self.transaction() as conn:
            row=conn.execute('SELECT payload FROM migration_info WHERE singleton=1').fetchone()
            return decode(row[0]) if row else None

    def read_research(self, research_id):
        """Return parameters, snapshot and revision in one consistent read transaction."""
        with self.transaction() as conn:
            row = conn.execute('SELECT * FROM researches WHERE id=?',(research_id,)).fetchone()
            if row is None:
                raise KeyError(research_id)
            state = decode(row['state'])
            records = {r['record_key']:decode(r['evidence']) for r in conn.execute(
                'SELECT record_key,evidence FROM research_results WHERE research_id=? ORDER BY position',(research_id,))}
            for a in conn.execute('SELECT * FROM assessments WHERE research_id=? ORDER BY record_key,profile_id,kind,ordinal',(research_id,)):
                field = next(k for k,v in ASSESSMENT_FIELDS.items() if v == a['kind'])
                target = records[a['record_key']].setdefault(field,{})
                if a['kind'] == 'history':
                    target.setdefault(a['profile_id'],[]).append(decode(a['payload']))
                else:
                    target[a['profile_id']] = decode(a['payload'])
            state['records'] = records
            if 'outcomes' in state:
                state['outcomes'] = {r['record_key']:r['outcome'] for r in conn.execute('SELECT * FROM research_outcomes WHERE research_id=? ORDER BY position',(research_id,))}
            if 'progress' in state:
                state['progress'] = {r['town_key']:decode(r['payload']) for r in conn.execute('SELECT * FROM research_progress WHERE research_id=? ORDER BY position',(research_id,))}
            return decode(row['parameters']), state, row['revision']

    def research_ids(self):
        with self.transaction() as conn:
            return [r[0] for r in conn.execute('SELECT id FROM researches ORDER BY id')]

    def save_profile(self, profile, *, expected=_UNSET, before_commit=None):
        """Retain known older profile payloads; referenced legacy versions may lack text."""
        profile_id,version = identifier(profile['id']),identifier(profile['version'])
        with self.transaction(write=True) as conn:
            if expected is not _UNSET:
                current = conn.execute('SELECT v.payload FROM club_profiles p JOIN club_profile_versions v ON v.profile_id=p.id AND v.version=p.current_version WHERE p.id=?',(profile_id,)).fetchone()
                if (decode(current[0]) if current else None) != expected:
                    raise ProfileUpdateConflict('Das Vereinsprofil wurde inzwischen geändert. Bitte neu auswählen.')
            self._profile_version(conn,profile_id,version)
            previous = conn.execute('SELECT payload FROM club_profile_versions WHERE profile_id=? AND version=?',
                                    (profile_id,version)).fetchone()[0]
            if previous is not None:
                existing = decode(previous)
                if not isinstance(existing, dict) or not isinstance(existing.get('text'), str):
                    raise StorageError('Ungültige gespeicherte Profilversion.')
                if existing['text'] != profile.get('text'):
                    raise ProfileVersionConflict('Diese Profilversion besitzt bereits einen anderen Text. Das bisherige Profil bleibt unverändert.')
            if before_commit is not None: before_commit()
            conn.execute('UPDATE club_profile_versions SET payload=? WHERE profile_id=? AND version=?',
                         (encode(profile),profile_id,version))
            conn.execute('UPDATE club_profiles SET current_version=?, position=COALESCE(position,(SELECT COALESCE(MAX(position),-1)+1 FROM club_profiles)) WHERE id=?',
                         (version,profile_id))

    def profiles(self):
        with self.transaction() as conn:
            return {r['id']:decode(r['payload']) for r in conn.execute('SELECT p.id,v.payload FROM club_profiles p JOIN club_profile_versions v ON v.profile_id=p.id AND v.version=p.current_version ORDER BY p.position')}

    def profile_versions(self, profile_id):
        with self.transaction() as conn:
            return {r['version']:decode(r['payload']) if r['payload'] is not None else None for r in conn.execute('SELECT version,payload FROM club_profile_versions WHERE profile_id=?',(profile_id,))}

    @staticmethod
    def _has_ai_options(conn):
        return conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='ai_options'"
        ).fetchone() is not None

    @staticmethod
    def _valid_ai_option(key, value):
        if key == 'provider':
            return (isinstance(value, dict) and set(value) == {'provider'}
                    and value['provider'] in ('ollama', 'openai'))
        return (key.startswith('profile:') and isinstance(value, dict)
                and set(value) == {'version', 'text'} and isinstance(value['version'], str)
                and isinstance(value['text'], str) and len(value['text']) <= 4000)

    def ai_option(self, key, default):
        with self.transaction() as conn:
            if not self._has_ai_options(conn):
                return default
            row = conn.execute('SELECT payload FROM ai_options WHERE key=?', (key,)).fetchone()
            if row is None:
                return default
            value = decode(row[0])
            if not self._valid_ai_option(key, value):
                raise StorageError('Ungültige Einstellung für den KI-Anbieter.')
            return value

    def save_ai_option(self, key, value):
        if not self._valid_ai_option(key, value):
            raise StorageError('Ungültige Einstellung für den KI-Anbieter.')
        with self.transaction(write=True) as conn:
            conn.execute('CREATE TABLE IF NOT EXISTS ai_options '
                         '(key TEXT PRIMARY KEY, payload TEXT NOT NULL)')
            conn.execute('INSERT INTO ai_options VALUES (?,?) '
                         'ON CONFLICT(key) DO UPDATE SET payload=excluded.payload', (key, encode(value)))

    def save_setting(self, key, value):
        # Only recognised application settings, never credential/password payloads.
        if key == 'user' and not isinstance(value,str):
            raise StorageError('Nur der Zefix-Benutzername darf gespeichert werden.')
        if key == 'ai-model' and (not isinstance(value,dict) or set(value)-{'name','digest'}):
            raise StorageError('Ungültige Modellauswahl.')
        if key == 'catalogs' and (not isinstance(value,dict) or set(value)-{'towns','forms','date'}):
            raise StorageError('Ungültiger Katalog.')
        if key == 'connection-status' and (not isinstance(value,dict) or set(value)-{'ok','date'}):
            raise StorageError('Ungültiger Verbindungsstatus.')
        with self.transaction(write=True) as conn:
            if key == 'ai-model':
                self._model(conn,value.get('name'),value.get('digest'))
            conn.execute('INSERT INTO settings VALUES (?,?) ON CONFLICT(key) DO UPDATE SET payload=excluded.payload',(key,encode(value)))

    def setting(self, key, default=None):
        with self.transaction() as conn:
            row = conn.execute('SELECT payload FROM settings WHERE key=?',(key,)).fetchone()
            return decode(row[0]) if row else default

    def save_cache(self, key, raw, fetched_at):
        if raw.get('source') != 'LINDAS' or raw.get('uri') != key:
            raise StorageError('Ungültige öffentliche Cache-Daten.')
        with self.transaction(write=True) as conn:
            self._organization(conn,key)
            payload = {k:v for k,v in raw.items() if k in CACHE_FIELDS}
            conn.execute('INSERT INTO register_cache VALUES (?,?,?) ON CONFLICT(record_key) DO UPDATE SET fetched_at=excluded.fetched_at,payload=excluded.payload',(key,fetched_at,encode(payload)))

    def cached(self, key):
        """Raw cache entry only. Active cache service enforces its existing TTL."""
        with self.transaction() as conn:
            row = conn.execute('SELECT fetched_at,payload FROM register_cache WHERE record_key=?',(key,)).fetchone()
            return (decode(row['payload']),row['fetched_at']) if row else None

    @staticmethod
    def validate_request_state(value):
        # Reuse the exact keys and numeric constraints of the active request gate.
        import math
        if not isinstance(value,dict) or set(value)-{'last_end','next_at','blocked_until'} or any(type(v) not in (int,float) or not math.isfinite(v) or v<0 for v in value.values()):
            raise StorageError('Ungültiger Schnittstellenschutz.')

    def save_request_state(self, value):
        self.validate_request_state(value)
        with self.transaction(write=True) as conn:
            conn.execute('INSERT INTO request_state VALUES (1,?) ON CONFLICT(singleton) DO UPDATE SET payload=excluded.payload',(encode(value),))

    def request_state(self, default=None):
        with self.transaction() as conn:
            row = conn.execute('SELECT payload FROM request_state WHERE singleton=1').fetchone()
            return decode(row[0]) if row else ({} if default is None else default)
