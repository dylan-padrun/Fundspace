"""One-time, local JSON/JSONL migration. No credentials, network or model calls.

Run before Streamlit with every older Fundspace process closed. Original data
is read only. A verified backup and a staging database precede activation.
"""
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import sys
import uuid

from fundspace.storage import legacy, journal
from fundspace.platform_support import private_dir, private_file, protect_private_tree
from fundspace.storage.sqlite_store import SQLiteStore, StorageError, DATABASE_NAME, CACHE_FIELDS, SCHEMA_VERSION

MARKER = '.sqlite-activated'
SETTINGS = {'catalogs.json':'catalogs','connection-status.json':'connection-status','ai-model.json':'ai-model'}


def _stamp(path):
    return datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat()


def manifest(root):
    """Read every original file, including PDFs and unrecognised legacy files."""
    result={}
    if not root.exists(): return result
    for p in sorted(root.rglob('*')):
        if p.is_symlink() or (hasattr(p,'is_junction') and p.is_junction()):
            raise StorageError('Verknüpfungen im Datenordner müssen vor der Migration geprüft werden.')
        if p.is_dir(): continue
        if not p.is_file(): raise StorageError('Nicht unterstützte Datei im Datenordner.')
        h=hashlib.sha256()
        with p.open('rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
        result[p.relative_to(root).as_posix()]={'size':p.stat().st_size,'sha256':h.hexdigest()}
    return result


@contextmanager
def migration_lock(root):
    # Separate OS lock guards concurrent new-version launchers. Older versions
    # do not know this lock; closing them is an explicit prerequisite.
    path=root.parent/(root.name+'.migration.lock')
    path.parent.mkdir(parents=True,exist_ok=True)
    private_file(path, create=True)
    with path.open('a+b') as f:
        if f.tell()==0: f.write(b'0'); f.flush()
        f.seek(0)
        if os.name=='nt':
            import msvcrt
            try: msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            except OSError as exc: raise StorageError('Eine Migration läuft bereits.') from exc
            try: yield
            finally:
                f.seek(0); msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
        else:
            import fcntl
            try: fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError as exc: raise StorageError('Eine Migration läuft bereits.') from exc
            try: yield
            finally: fcntl.flock(f.fileno(),fcntl.LOCK_UN)


def _verify_active(root, *, full=True):
    db=SQLiteStore(root/DATABASE_NAME)
    # Never initialize or recreate an existing/missing activated database.
    if full and db.integrity_check() != (['ok'], []):
        raise StorageError('Datenbank-Integritätsprüfung fehlgeschlagen. Bitte Sicherung prüfen; keine automatische Reparatur.')
    info=db.migration_info()
    if not isinstance(info,dict) or info.get('verified') is not True:
        raise StorageError('Die Datenbank besitzt keinen bestätigten Migrationsstand.')
    return info


def _mark(root):
    p=root/MARKER
    if not p.exists():
        private_file(p, create=True)
        with p.open('wb') as f:
            f.write(b'Fundspace SQLite active\n'); f.flush(); os.fsync(f.fileno())


def _settings(snapshot, db, known, warnings):
    result={}
    p=snapshot/'settings.json'
    if p.exists():
        value=legacy.load(p)
        if not isinstance(value,dict) or set(value)-{'user'} or ('user' in value and not isinstance(value['user'],str)):
            # No unrecognised credential fields may enter the database.
            raise StorageError('Unbekanntes Format der Zugangseinstellungen; Originaldatei bleibt erhalten.')
        if 'user' in value: result['user']=value['user']
        known.add('settings.json')
    for name,key in SETTINGS.items():
        p=snapshot/name
        if p.exists():
            value=legacy.load(p)
            if key=='ai-model' and (not isinstance(value,dict) or not isinstance(value.get('name'),str) or not value['name'] or (value.get('digest') is not None and not isinstance(value['digest'],str))):
                raise StorageError('Ungültige bisherige Modellauswahl.')
            if key=='catalogs' and (not isinstance(value,dict) or not isinstance(value.get('towns'),list) or not isinstance(value.get('forms'),list)):
                raise StorageError('Ungültige bisherige Registerkataloge.')
            if key=='connection-status' and (not isinstance(value,dict) or type(value.get('ok')) is not bool):
                raise StorageError('Ungültiger bisheriger Verbindungsstatus.')
            result[key]=value; known.add(name)
    for key,value in result.items():
        db.save_setting(key,value)
        if db.setting(key)!=value: raise StorageError('Einstellungen nicht vollständig übernommen.')
    if (snapshot/'request-settings.json').exists():
        # Removed from the active application in v0.9.14; retain original in backup.
        known.add('request-settings.json')
        warnings.append('Frühere globale Abrufgeschwindigkeit: archiviert, seit v0.9.14 nicht mehr aktiv.')
    return len(result)


def _profiles(snapshot, db, known, warnings):
    p=snapshot/'profiles.json'
    profiles=legacy.load(p,{})
    if p.exists(): known.add('profiles.json')
    if not isinstance(profiles,dict): raise StorageError('Ungültige Vereinsprofile.')
    for key,profile in profiles.items():
        if not isinstance(profile,dict) or profile.get('id')!=key or not isinstance(profile.get('version'),str) or not isinstance(profile.get('text'),str) or not isinstance(profile.get('name'),str):
            raise StorageError('Ungültiges Vereinsprofil.')
        # Prevent path traversal while checking profile PDFs; legacy data is untrusted.
        if Path(key).name!=key or Path(profile['version']).name!=profile['version'] or any(c in key or c in profile['version'] for c in ('\\',':')) or key in ('.','..') or profile['version'] in ('.','..'):
            raise StorageError('Ungültige Profilkennung.')
        pdf=snapshot/'profiles'/key/(profile['version']+'.pdf')
        if not pdf.is_file(): warnings.append('Ein aktuelles Profil-PDF fehlt; gespeicherter Profiltext bleibt erhalten.')
        elif len(profile['version'])==64 and hashlib.sha256(pdf.read_bytes()).hexdigest()!=profile['version']:
            raise StorageError('Ein vorhandenes Profil-PDF stimmt nicht mit seiner Versionskennung überein.')
        db.save_profile(profile)
    for p in (snapshot/'profiles').rglob('*.pdf'):
        known.add(p.relative_to(snapshot).as_posix())
    if db.profiles()!=profiles or list(db.profiles())!=list(profiles): raise StorageError('Vereinsprofile nicht vollständig übernommen.')
    return len(profiles)


def _researches(snapshot,db,known,warnings):
    count=records=assessments=0; deadline=0; ids=[]
    directory=snapshot/'researches'
    if directory.exists() and not directory.is_dir(): raise StorageError('Ungültiger Rechercheordner.')
    for p in sorted(directory.iterdir()) if directory.exists() else []:
        if not p.is_dir(): continue
        params_path=p/'parameters.json'; state_path=p/'state.json'; journal_path=p/'records.jsonl'
        if not params_path.is_file() or not state_path.is_file():
            raise StorageError('Ein Rechercheordner enthält keinen vollständigen Arbeitsstand.')
        params=legacy.load(params_path)
        if not isinstance(params,dict): raise StorageError('Ungültige Rechercheparameter.')
        state=legacy.state(p)
        if '_revision' in state: raise StorageError('Unbekannte Revisionsdaten im bisherigen Arbeitsstand.')
        if state.get('journal_warning'): warnings.append('Eine Recherche enthält eine unvollständige letzte Journalzeile; nur bestätigte Einträge übernommen, Rest im Original und Backup erhalten.')
        for f in (params_path,state_path,journal_path):
            if f.exists(): known.add(f.relative_to(snapshot).as_posix())
        for f in p.glob('journal-tail-*.bak'): known.add(f.relative_to(snapshot).as_posix())
        db.create_research(p.name,params,state,created_at=_stamp(params_path),updated_at=_stamp(state_path))
        imported=db.read_research(p.name)
        if imported!=(params,state,0) or list(imported[1]['records'])!=list(state['records']) or list(imported[1].get('outcomes',{}))!=list(state.get('outcomes',{})):
            raise StorageError('Recherche konnte nicht verlustfrei übernommen werden.')
        if db.created_at(p.name)!=_stamp(params_path): raise StorageError('Recherchezeitpunkt nicht übernommen.')
        ids.append(p.name); count+=1; records+=len(state['records'])
        for r in state['records'].values():
            assessments+=len(r.get('assessments',{}))+len(r.get('assessment_failures',{}))+sum(len(x) for x in r.get('assessment_history',{}).values())
        if state.get('retry_until'):
            dt=datetime.fromisoformat(state['retry_until']); dt=dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
            deadline=max(deadline,dt.timestamp())
    if db.research_ids()!=sorted(ids): raise StorageError('Recherchen nicht vollständig übernommen.')
    return count,records,assessments,deadline


def _cache(snapshot,db,known,warnings):
    count=0
    for p in sorted((snapshot/'cache'/'register-v1').glob('*.json')):
        entry=legacy.load(p)
        if not isinstance(entry,dict) or set(entry)!={'raw','date'} or not isinstance(entry['raw'],dict) or set(entry['raw'])-CACHE_FIELDS:
            raise StorageError('Unbekanntes Format im Register-Cache.')
        raw,date=entry['raw'],entry['date']; key=raw.get('uri')
        from fundspace.services.sources import valid_uri
        if not valid_uri(key) or p.stem!=key.rsplit('/',1)[-1] or raw.get('source')!='LINDAS': raise StorageError('Ungültige Cache-Identität.')
        dt=datetime.fromisoformat(date)
        if dt.tzinfo is None: raise StorageError('Ungültiger Cache-Zeitpunkt.')
        db.save_cache(key,raw,date)
        if db.cached(key)!=(raw,date): raise StorageError('Cache nicht vollständig übernommen.')
        known.add(p.relative_to(snapshot).as_posix()); count+=1
    return count


def migrate(root):
    """Caller has closed all old application processes. Returns report, idempotently."""
    root=Path(root).absolute(); private_dir(root)
    root=root.resolve()
    with migration_lock(root):
        protect_private_tree(root)
        backup_parent=root.parent/(root.name+'-backups')
        if backup_parent.exists() or backup_parent.is_symlink(): protect_private_tree(backup_parent)
        active=root/DATABASE_NAME
        if active.exists():
            info=_verify_active(root); _mark(root); return info
        if (root/MARKER).exists(): raise StorageError('Aktive Datenbank fehlt. Keine erneute Migration aus veralteten Originaldaten.')
        before=manifest(root)
        # Backups outside the working directory prevent recursive copies and
        # leave the original data folder byte-for-byte intact until activation.
        backup_parent=root.parent/(root.name+'-backups')
        private_dir(backup_parent)
        if shutil.disk_usage(root).free < sum(v['size'] for v in before.values())*2+1024*1024:
            raise StorageError('Nicht genügend freier Speicherplatz für Sicherung und Migration.')
        token=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:8]
        backup=backup_parent/('vor-sqlite-'+token)
        shutil.copytree(root,backup,copy_function=shutil.copy2)
        protect_private_tree(backup)
        if manifest(backup)!=before or manifest(root)!=before: raise StorageError('Originaldaten haben sich während der Sicherung verändert. Alle alten Prozesse schliessen.')
        # Staging file must be on the same volume as active DB for atomic rename.
        stage=backup_parent/('staging-'+token+'.db')
        db=SQLiteStore(stage)
        known=set(); warnings=[]
        try:
            db.initialize()
            profiles=_profiles(backup,db,known,warnings)
            settings=_settings(backup,db,known,warnings)
            researches,records,assessments,deadline=_researches(backup,db,known,warnings)
            cached=_cache(backup,db,known,warnings)
            protection=backup/'request-protection.json'
            if protection.exists():
                request=legacy.load(protection); known.add('request-protection.json')
            else:
                request = {}
            # Validate before merging so an invalid saved deadline cannot be masked.
            db.validate_request_state(request)
            if deadline > request.get('blocked_until', 0):
                request['blocked_until'] = deadline
            db.save_request_state(request)
            if db.request_state()!=request: raise StorageError('Anfragezustand nicht vollständig übernommen.')
            archived=sorted(set(before)-known-{'request.lock'})
            if archived: warnings.append(f'{len(archived)} weitere Dateien wurden unverändert gesichert; sie sind keine aktiven Datenbankfelder.')
            info={'verified':True,'schema':SCHEMA_VERSION,'backup':str(backup),'researches':researches,'records':records,'assessments':assessments,'profiles':profiles,'settings':settings,'cache_entries':cached,'files':len(before),'warnings':warnings,'archived_files':archived,'source_manifest':before}
            db.save_migration_info(info)
            if db.migration_info()!=info or db.integrity_check()!=(['ok'],[]): raise StorageError('Datenbank-Integritätsprüfung fehlgeschlagen.')
            if manifest(root)!=before: raise StorageError('Originaldaten wurden während der Migration geändert. Aktivierung abgebrochen.')
            if active.exists(): raise StorageError('Datenbank wurde gleichzeitig angelegt.')
            os.replace(stage,active)
            _mark(root)
            return info
        finally:
            # Only temporary staging files owned by this migration may be removed.
            # The backup and all original application files remain unchanged.
            for file in (stage,Path(str(stage)+'-journal')):
                if file.exists(): file.unlink()


def _safe_file(root, relative):
    """Only ordinary files below the verified root; never follow links."""
    rel=Path(relative)
    if rel.is_absolute() or not rel.parts or any(part in ('.','..') or ':' in part or '\\' in part for part in rel.parts):
        raise StorageError('Unzulässiger Pfad bei der Altdatei-Bereinigung.')
    current=root
    for part in rel.parts:
        current=current/part
        if current.is_symlink() or (hasattr(current,'is_junction') and current.is_junction()):
            raise StorageError('Verknüpfung bei der Altdatei-Bereinigung; keine Löschung.')
    return current


def _fingerprint(path):
    if not path.is_file(): raise StorageError('Sicherungsdatei fehlt oder ist keine reguläre Datei.')
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return {'size':path.stat().st_size,'sha256':h.hexdigest()}


def cleanup_legacy(root):
    """Remove only imported, unchanged JSON/JSONL originals after activation.

    Keep the existing verified pre-migration backup and all unmapped files.
    Caller must close all previous Fundspace instances. Idempotent on restart.
    """
    root=Path(root).resolve()
    with migration_lock(root):
        if not (root/DATABASE_NAME).is_file() or not (root/MARKER).is_file():
            raise StorageError('Keine aktivierte SQLite-Datenbank; Altdateien bleiben erhalten.')
        info=_verify_active(root)
        source=info.get('source_manifest')
        archived=info.get('archived_files')
        if not isinstance(source,dict) or not isinstance(archived,list):
            raise StorageError('Migrationsnachweis fehlt; Altdateien bleiben erhalten.')
        candidates=[]
        for name,expected in source.items():
            if name in archived or Path(name).suffix.lower() not in ('.json','.jsonl'): continue
            path=_safe_file(root,name)
            if path.exists(): candidates.append((name,path,expected))
        if not candidates: return 0
        db=SQLiteStore(root/DATABASE_NAME)
        if db.integrity_check()!=(['ok'],[]):
            raise StorageError('SQLite-Integritätsprüfung fehlgeschlagen; keine Löschung.')
        backup=Path(info['backup'])
        parent=root.parent/(root.name+'-backups')
        if backup.parent!=parent or not backup.name.startswith('vor-sqlite-'):
            raise StorageError('Sicherungspfad nicht bestätigt; keine Löschung.')
        if _safe_file(root.parent,backup.relative_to(root.parent).as_posix())!=backup or not backup.is_dir():
            raise StorageError('Migrationssicherung fehlt; keine Löschung.')
        # Preflight all candidates before deleting any of them.
        for name,path,expected in candidates:
            if _fingerprint(path)!=expected or _fingerprint(_safe_file(backup,name))!=expected:
                raise StorageError('Altdatei oder Sicherung wurde geändert; keine Löschung.')
        for name,path,expected in candidates:
            # Detect a change since preflight (old versions must still be closed).
            if _fingerprint(path)!=expected:
                raise StorageError('Altdatei wurde während der Bereinigung geändert.')
            path.unlink()
        # Remove only empty former data directories, not PDFs or unknown files.
        directories={path.parent for _,path,_ in candidates if path.parent!=root}
        for folder in list(directories):
            directories.update(p for p in folder.parents if p!=root and root in p.parents)
        for folder in sorted(directories,key=lambda p:len(p.parts),reverse=True):
            try: folder.rmdir()
            except OSError: pass
        return len(candidates)


def main():
    from fundspace.storage import core
    root=core.ROOT
    try:
        if not (root/DATABASE_NAME).exists() and not (root/MARKER).exists() and root.exists() and any(root.iterdir()):
            print('Einmalige Umstellung auf SQLite. Alle aelteren Fundspace-Fenster UND Server zuerst schliessen.')
            if input('Sind alle alten Fundspace-Prozesse beendet? [j/N]: ').strip().lower()!='j':
                print('Migration nicht gestartet.'); return 1
        already_active=(root/DATABASE_NAME).exists()
        info=migrate(root)
        try:
            removed=cleanup_legacy(root)
            if removed: print(f'{removed} migrierte JSON-/JSONL-Altdateien entfernt. Lokale Sicherung bleibt erhalten.')
        except (OSError,ValueError,TypeError,KeyError,sqlite3.Error) as exc:
            print('Altdateien konnten nicht vollstaendig bereinigt werden. Die lokale Sicherung bleibt erhalten.')
            if isinstance(exc,StorageError): print(str(exc))
        if already_active:
            print("SQLite bereit. Keine erneute Migration erforderlich."); return 0
        print(f"SQLite bereit. {info['researches']} Recherchen, {info['records']} Organisationen, {info['assessments']} Bewertungseintraege uebernommen.")
        print('Sicherung: '+info['backup'])
        for warning in info['warnings']: print('Hinweis: '+warning)
        return 0
    except (OSError,ValueError,TypeError,KeyError,AttributeError,sqlite3.Error,EOFError) as exc:
        # Only our own controlled storage messages may be shown, never raw data.
        print('Migration abgebrochen. Die bisherigen Daten wurden nicht geloescht. Bitte Sicherung und Datenordner pruefen.')
        if isinstance(exc,StorageError): print(str(exc))
        return 1

if __name__=='__main__': sys.exit(main())
