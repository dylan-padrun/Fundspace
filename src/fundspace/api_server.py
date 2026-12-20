"""Same-origin local HTTP API for the React interface.

The server is intended for one local user and one process per data directory.
All register requests continue through fundspace.services.request_control.
"""
from __future__ import annotations

from functools import wraps
from io import BytesIO
from contextlib import asynccontextmanager
import hashlib
import json
import os
import threading
import time
import uuid
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from fundspace import platform_support
from fundspace.services import ai, importer, openai_api, request_control, sources
from fundspace.storage import core
from fundspace.services.views import assessment as assessment_view, research as research_view

_ROOT = Path(__file__).resolve().parent / "web" / "static"
_WORKER_LOCK = threading.Lock()
_WORKER: dict = {"thread": None, "stop": None, "job": None, "error": None}
_AI_WORKER_LOCK = threading.Lock()
_AI_WORKER: dict = {"thread": None, "job": None, "profile": None, "error": None}
_COUNT_CONFIRMATIONS: dict[str, tuple[str, int, float]] = {}
@asynccontextmanager
async def _single_instance(app):
    """Keep another Fundspace frontend from writing the same database."""
    platform_support.require_windows()
    from fundspace.platform_support import private_dir, private_file
    private_dir(core.ROOT)
    lock_path = core.ROOT / "server.lock"
    private_file(lock_path, create=True)
    from fundspace.storage.migration import _verify_active
    with lock_path.open("a+b") as lock_file:
        if os.name == "nt":
            import msvcrt
            lock_file.seek(0)
            if lock_file.read(1) == b"":
                lock_file.seek(0)
                lock_file.write(b"0")
                lock_file.flush()
            lock_file.seek(0)
            try:
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                raise RuntimeError("Fundspace läuft bereits mit diesem Datenordner.") from None
            try:
                _verify_active(core.ROOT, full=True)
                yield
            finally:
                lock_file.seek(0)
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            try:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise RuntimeError("Fundspace läuft bereits mit diesem Datenordner.") from None
            try:
                _verify_active(core.ROOT, full=True)
                yield
            finally:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


app = FastAPI(title="Fundspace local API", docs_url=None, redoc_url=None, lifespan=_single_instance)


@app.middleware("http")
async def same_origin_local_only(request: Request, call_next):
    parsed_host = urlsplit("//" + request.headers.get("host", ""))
    host = parsed_host.hostname or ""
    if host not in {"127.0.0.1", "localhost"}:
        return JSONResponse({"detail": "Lokaler Zugriff erforderlich."}, status_code=403)
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        origin = request.headers.get("origin")
        try:
            parsed_origin = urlsplit(origin or "")
            same_origin = (parsed_origin.scheme == request.url.scheme
                           and parsed_origin.hostname == host
                           and parsed_origin.port == request.url.port
                           and parsed_origin.username is None and parsed_origin.password is None
                           and parsed_origin.path == "" and not parsed_origin.query and not parsed_origin.fragment)
        except ValueError:
            same_origin = False
        if not same_origin:
            return JSONResponse({"detail": "Unzulässiger Anfrageursprung."}, status_code=403)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = "default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'"
    response.headers["Cache-Control"] = "no-store"
    return response


def _job_path(job_id: str) -> Path:
    if not isinstance(job_id, str) or len(job_id) != 32 or any(c not in "0123456789abcdef" for c in job_id):
        raise HTTPException(404, "Recherche nicht gefunden.")
    path = core.ROOT / "researches" / job_id
    try:
        core.parameters(path)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, core.sqlite3.Error):
        raise HTTPException(404, "Recherche nicht gefunden.") from None
    return path


def _safe_error(exc: Exception, action: str) -> HTTPException:
    from fundspace.services.user_messages import explain
    return HTTPException(400, explain(exc, action))


def _selection_signature(towns, forms, config):
    value = {"towns": sorted(str(t["bfsId"]) for t in towns),
             "forms": sorted(str(f["uid"]) for f in forms), "request_config": config}
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _validated_selection(towns, forms):
    if not isinstance(towns, list) or not towns or not isinstance(forms, list) or not forms:
        raise HTTPException(422, "Wähle mindestens eine Gemeinde und eine Rechtsform.")
    catalogs = core.load(core.ROOT / "catalogs.json", {})
    valid_towns = {str(t.get("bfsId")): t for t in catalogs.get("towns", [])}
    valid_forms = {str(f.get("uid")): f for f in catalogs.get("forms", [])}
    try:
        canonical_towns = [valid_towns[str(t["bfsId"])] for t in towns]
        canonical_forms = [valid_forms[str(f["uid"])] for f in forms]
    except (KeyError, TypeError, AttributeError):
        raise HTTPException(409, "Auswahl stimmt nicht mehr mit den amtlichen Listen überein.") from None
    if len({str(t["bfsId"]) for t in canonical_towns}) != len(canonical_towns) or len({str(f["uid"]) for f in canonical_forms}) != len(canonical_forms):
        raise HTTPException(422, "Die Auswahl enthält doppelte Einträge.")
    return canonical_towns, canonical_forms


def _exclusive_start(action):
    """Serialize the idle check and launch, including creation of a new job."""
    @wraps(action)
    def guarded(*args, **kwargs):
        with _WORKER_LOCK:
            thread = _WORKER.get("thread")
            if thread and thread.is_alive():
                raise HTTPException(409, "Pausiere oder beende zuerst den Registerabruf.")
            if _AI_WORKER_LOCK.locked():
                raise HTTPException(409, "Bitte warte, bis die KI-Bewertung beendet ist.")
            return action(*args, **kwargs)
    return guarded


def _launch_import(path: Path) -> None:
    stop = threading.Event()
    _WORKER.update(thread=None, stop=stop, job=path.name, error=None)

    def run():
        try:
            importer.run(path, None, stop, on_storage_error=lambda: _WORKER.update(error="Speicherfehler"))
        except Exception:
            _WORKER.update(error="Recherche unterbrochen. Gespeicherte Ergebnisse bleiben erhalten.")
    thread = threading.Thread(target=run, name="fundspace-import", daemon=True)
    _WORKER["thread"] = thread
    thread.start()


def _summaries():
    active = _WORKER.get("job") if _WORKER.get("thread") and _WORKER["thread"].is_alive() else None
    rows = []
    for path, params, created, state, count in core.research_summaries(include_state=True):
        try:
            if params.get("manual"):
                status = "Manuelle Liste"
            elif path.name == active:
                status = "Pause angefordert" if _WORKER["stop"].is_set() else "Läuft"
            else:
                status = research_view.effective_status(state, False)
            title, date = research_view.title_and_date(params, created)
            towns = [{"bfsId": town.get("bfsId"), "name": town["name"], "canton": town.get("canton")}
                     for town in params.get("towns", [])]
            rows.append({"id": path.name, "title": title, "date": date, "status": status,
                         "towns": towns, "forms": params.get("forms", []), "archived": params.get("archived") is True,
                         "created_at": params.get("created_at") or created,
                         "all_forms": bool(params.get("all_forms")),
                         "interval_seconds": request_control.interval(params.get("request_config", request_control.DEFAULT)),
                         "saved": count, "partial": core.is_partial(state, params),
                         "processed": state.get("processed", 0), "limit": params.get("limit"),
                         "estimated_total": params.get("estimated_total"),
                         "counters": state.get("counters", {}),
                         "error": importer.safe_error(state.get("error")) if state.get("error") else (_WORKER.get("error") if path.name == _WORKER.get("job") else None),
                         "request_state": request_control.snapshot() if path.name == active else None})
        except (ValueError, OSError, TypeError, KeyError, AttributeError, core.sqlite3.Error):
            rows.append({"id": path.name, "title": "Beschädigter Arbeitsstand", "date": "",
                         "status": "Sicherung prüfen", "saved": 0, "partial": True})
    return rows


@app.get("/api/health")
def health():
    return {"status": "ok", "version": "0.9.22-rc.2", "storage": "SQLite"}


@app.get("/api/catalogs")
def get_catalogs():
    try:
        data = core.load(core.ROOT / "catalogs.json", {})
        return {"ready": bool(data.get("towns") and data.get("forms")), "catalogs": data}
    except (OSError, ValueError, TypeError, KeyError, AttributeError, core.sqlite3.Error) as exc:
        raise _safe_error(exc, "catalogs")


@app.get("/api/settings")
def get_settings():
    try:
        user = core.load(core.ROOT / "settings.json", {}).get("user")
        connection = core.load(core.ROOT / "connection-status.json", {})
        try:
            key_saved, credential_error = platform_support.openai_key_saved(), False
        except platform_support.CredentialError:
            key_saved, credential_error = False, True
        return {"zefix_user_saved": bool(user), "connection": connection,
                "provider": core.ai_provider(), "model": core.active_model(),
                "openai_key_saved": key_saved, "credential_error": credential_error,
                "data_folder": str(core.ROOT)}
    except (OSError, ValueError, TypeError, KeyError, AttributeError, core.sqlite3.Error) as exc:
        raise _safe_error(exc, "settings")


@app.get("/api/models")
def get_models():
    try:
        return {"models": ai.available_models(), "selected": core.selected_model()}
    except ai.AIError as exc:
        raise HTTPException(503, str(exc))


@app.get("/api/profiles")
def get_profiles():
    try:
        return [_profile_response(p) for p in core.profiles().values()]
    except (OSError, ValueError, TypeError, KeyError, AttributeError, core.sqlite3.Error) as exc:
        raise _safe_error(exc, "load_profiles")


@app.get("/api/researches")
def get_researches():
    try:
        return _summaries()
    except (OSError, ValueError, TypeError, KeyError, AttributeError, core.sqlite3.Error) as exc:
        raise _safe_error(exc, "researches")


@app.post("/api/zefix/setup")
def setup_zefix(payload: dict):
    user, password = payload.get("user"), payload.get("password")
    if not isinstance(user, str) or not user.strip() or not isinstance(password, str) or not password:
        raise HTTPException(422, "Benutzername und Passwort sind erforderlich.")
    try:
        backend = platform_support.credential_backend()
        towns, forms = sources.catalogs((user.strip(), password))
        if (not towns or not forms
                or any(not isinstance(t, dict) or not {"bfsId", "name", "canton"} <= set(t) for t in towns)
                or any(not isinstance(f, dict) or "uid" not in f for f in forms)):
            raise ValueError("Amtliche Auswahllisten haben ein unerwartetes Format.")
        platform_support.set_password(user.strip(), password, backend)
        core.save(core.ROOT / "settings.json", {"user": user.strip()})
        core.save(core.ROOT / "catalogs.json", {"towns": towns, "forms": forms, "date": core.now()})
        core.save(core.ROOT / "connection-status.json", {"ok": True, "date": core.now()})
        return {"ready": True, "towns": len(towns), "forms": len(forms)}
    except Exception as exc:
        core.save(core.ROOT / "connection-status.json", {"ok": False, "date": core.now()})
        raise _safe_error(exc, "zefix")


@app.post("/api/zefix/refresh")
def refresh_catalogs():
    try:
        user = core.load(core.ROOT / "settings.json", {}).get("user")
        password = platform_support.get_password(user)
        towns, forms = sources.catalogs((user, password))
        core.save(core.ROOT / "catalogs.json", {"towns": towns, "forms": forms, "date": core.now()})
        core.save(core.ROOT / "connection-status.json", {"ok": True, "date": core.now()})
        return {"ready": True, "towns": len(towns), "forms": len(forms)}
    except Exception as exc:
        core.save(core.ROOT / "connection-status.json", {"ok": False, "date": core.now()})
        raise _safe_error(exc, "zefix")


@app.post("/api/zefix/check")
def check_zefix_connection():
    try:
        user = core.load(core.ROOT / "settings.json", {}).get("user")
        password = platform_support.get_password(user)
        towns, forms = sources.catalogs((user, password))
        if not towns or not forms:
            raise ValueError("Amtliche Auswahllisten haben ein unerwartetes Format.")
        core.save(core.ROOT / "connection-status.json", {"ok": True, "date": core.now()})
        return {"ok": True, "date": core.now()}
    except Exception as exc:
        core.save(core.ROOT / "connection-status.json", {"ok": False, "date": core.now()})
        raise _safe_error(exc, "zefix")


@app.post("/api/research-count")
def count_research(payload: dict):
    towns, forms = payload.get("towns"), payload.get("forms")
    try:
        towns, forms = _validated_selection(towns, forms)
        cfg = request_control.validated(payload.get("request_config", request_control.DEFAULT))
        with request_control.configured(cfg):
            count = sources.count(towns, forms)
        signature = _selection_signature(towns, forms, cfg)
        token = uuid.uuid4().hex
        _COUNT_CONFIRMATIONS[token] = (signature, count, time.monotonic() + 1200)
        for old, value in list(_COUNT_CONFIRMATIONS.items()):
            if value[2] < time.monotonic():
                _COUNT_CONFIRMATIONS.pop(old, None)
        return {"count": count, "confirmation": token,
                "coverage": "Die Trefferzahl beschreibt die verfügbaren aktiven Einträge der verwendeten Registerquelle."}
    except HTTPException:
        raise
    except Exception as exc:
        raise _safe_error(exc, "count")


@app.post("/api/researches")
@_exclusive_start
def create_research(payload: dict):
    towns, forms = payload.get("towns"), payload.get("forms")
    count = payload.get("count")
    limit = payload.get("limit")
    confirmation = payload.get("confirmation")
    if type(count) is not int or count < 1 or type(limit) is not int or not 1 <= limit <= count or not isinstance(confirmation, str):
        raise HTTPException(422, "Ermittle zuerst die Trefferzahl und bestätige, wie viele Einträge du abrufen möchtest.")
    cfg = payload.get("request_config", request_control.DEFAULT)
    try:
        cfg = request_control.validated(cfg)
        towns, forms = _validated_selection(towns, forms)
        saved = _COUNT_CONFIRMATIONS.pop(confirmation, None)
        if not saved or saved[2] < time.monotonic() or saved[:2] != (_selection_signature(towns, forms, cfg), count):
            raise HTTPException(409, "Die Trefferzahl passt nicht mehr zur Auswahl. Bitte erneut ermitteln.")
        path = core.new_job({"towns": towns, "forms": forms, "limit": limit, "estimated_total": count,
                             "all_forms": False, "created_at": core.now(), "request_config": cfg})
        _launch_import(path)
        return {"id": path.name, "status": "Läuft"}
    except HTTPException:
        raise
    except Exception as exc:
        raise _safe_error(exc, "start_research")


@app.get("/api/researches/{job_id}")
def get_research(job_id: str):
    path = _job_path(job_id)
    try:
        params, state, _created, saved, _revision = core.research_overview(path)
        active = bool(_WORKER.get("thread") and _WORKER["thread"].is_alive() and _WORKER.get("job") == job_id)
        status = research_view.effective_status(state, active)
        progress = {"processed": state.get("processed", 0), "saved": saved,
                    "error": importer.safe_error(state.get("error")) if state.get("error") else None}
        return {"id": job_id, "parameters": params, "progress": progress, "status": status,
                "active": active, "worker_error": _WORKER.get("error") if active else None}
    except (OSError, ValueError, TypeError, KeyError, AttributeError, core.sqlite3.Error) as exc:
        raise _safe_error(exc, "research")


@app.post("/api/researches/{job_id}/archive")
@_exclusive_start
def archive_research(job_id: str, payload: dict):
    path = _job_path(job_id)
    archived = payload.get("archived")
    if type(archived) is not bool:
        raise HTTPException(422, "Die Recherche konnte nicht archiviert oder wiederhergestellt werden. Lade die Übersicht neu und versuche es erneut.")
    try:
        params, state, _, _, _ = core.research_overview(path)
        if archived and not (params.get("manual") or state["status"] in {"Abgeschlossen", "Limit erreicht"}):
            raise HTTPException(409, "Nur erledigte Recherchen und manuelle Listen können archiviert werden.")
        core.store().set_research_archived(job_id, archived)
        return {"archived": archived}
    except (OSError, ValueError, TypeError, KeyError, AttributeError, core.sqlite3.Error) as exc:
        raise _safe_error(exc, "archive")


@app.post("/api/researches/{job_id}/pause")
def pause_research(job_id: str):
    _job_path(job_id)
    if not _WORKER.get("thread") or not _WORKER["thread"].is_alive() or _WORKER.get("job") != job_id:
        raise HTTPException(409, "Diese Recherche läuft nicht.")
    _WORKER["stop"].set()
    return {"status": "Pause angefordert"}


@app.post("/api/researches/{job_id}/resume")
@_exclusive_start
def resume_research(job_id: str):
    path = _job_path(job_id)
    try:
        state = core.state(path)
        allowed = {"Pausiert", "Unterbrochen", "Konfiguriert"}
        if state.get("status") == "Läuft":
            # A process restart turns a persisted running state into manual resume.
            allowed.add("Läuft")
        if state.get("status") not in allowed:
            raise HTTPException(409, "Diese Recherche kann aktuell nicht fortgesetzt werden.")
        _launch_import(path)
        return {"status": "Läuft"}
    except HTTPException:
        raise
    except Exception as exc:
        raise _safe_error(exc, "resume")


@app.get("/api/researches/{job_id}/results")
def get_results(job_id: str, q: str = "", profile_id: str | None = None, offset: int = 0, page_size: int = 50):
    if offset < 0 or page_size < 1 or page_size > 200:
        raise HTTPException(422, "Öffne die Ergebnisliste erneut.")
    path = _job_path(job_id)
    try:
        state = core.state(path)
        profile = core.profiles().get(profile_id) if profile_id else None
        if profile_id and not profile:
            raise HTTPException(404, "Vereinsprofil nicht gefunden.")
        model = core.active_model() if profile else None
        rows = core.rows(state, profile, model=model)
        filtered = [row for row in rows if q.casefold() in str(row[0]).casefold()]
        return {"rows": [dict(zip(core.HEADERS, row)) for row in filtered[offset:offset + page_size]], "total": len(rows),
                "visible": len(filtered), "status": state.get("status"),
                "partial": core.is_partial(state, core.parameters(path))}
    except HTTPException:
        raise
    except (OSError, ValueError, TypeError, KeyError, AttributeError, core.sqlite3.Error) as exc:
        raise _safe_error(exc, "results")


@app.get("/api/researches/{job_id}/assessment-summary")
def get_assessment_summary(job_id: str, profile_id: str):
    path = _job_path(job_id)
    if not isinstance(profile_id, str):
        raise HTTPException(422, "Wähle ein Vereinsprofil.")
    profile = core.profiles().get(profile_id)
    if not profile:
        raise HTTPException(404, "Vereinsprofil nicht gefunden.")
    try:
        snapshot = core.state(path)
        return {"total": len(snapshot["records"]), "counts": assessment_view.counts(snapshot, profile)}
    except (OSError, ValueError, TypeError, KeyError, AttributeError, core.sqlite3.Error) as exc:
        raise _safe_error(exc, "assessment_summary")


@app.post("/api/researches/{job_id}/organizations")
@_exclusive_start
def add_organization(job_id: str, payload: dict):
    path = _job_path(job_id)
    values = {k: payload.get(k, "") for k in ("name", "form", "town", "purpose", "source")}
    if not isinstance(values["name"], str) or not values["name"].strip() or not isinstance(values["source"], str) or not values["source"].strip():
        raise HTTPException(422, "Name und Quelle sind erforderlich.")
    if any(not isinstance(value, str) or len(value) > 20000 for value in values.values()):
        raise HTTPException(422, "Ein Feld enthält ungültige oder zu lange Angaben.")
    try:
        with importer.LOCK:
            core.manual(path, values["name"].strip(), values["form"], values["town"], values["purpose"], values["source"].strip())
        return {"saved": True}
    except Exception as exc:
        raise _safe_error(exc, "organization")


@app.get("/api/researches/{job_id}/export")
def export_research(job_id: str, profile_id: str | None = None):
    path = _job_path(job_id)
    try:
        state = core.state(path)
        profile = core.profiles().get(profile_id) if profile_id else None
        if profile_id and not profile:
            raise HTTPException(404, "Vereinsprofil nicht gefunden.")
        model = core.active_model() if profile else None
        data = core.export(path, profile, state, model=model)
        kind = "Bewertung" if profile else "Registerliste"
        filename = f"{kind}_{job_id[:8]}{'_Teilstand' if core.is_partial(state, core.parameters(path)) else ''}.xlsx"
        return StreamingResponse(BytesIO(data), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                 headers={"Content-Disposition": f'attachment; filename="{filename}"'})
    except HTTPException:
        raise
    except Exception as exc:
        raise _safe_error(exc, "export")


def _profile_problem(profile):
    if len(core.profile_documents(profile)) > 1:
        return "Wähle im Vereinsprofil ein Bewertungs-PDF aus oder lade eine Zusammenfassung hoch."
    try:
        ai.validate_profile_text(profile.get("text"))
    except ai.AIError as exc:
        return str(exc)
    return None


def _profile_response(profile):
    return {"id": profile["id"], "name": profile["name"], "version": profile["version"],
            "assessment_problem": _profile_problem(profile),
            "documents": [{"id": d["id"], "name": d["name"]} for d in core.profile_documents(profile)]}


def _save_assessment_pdf(profile_id, name, document, uploads, original):
    manifest = json.dumps([(document["id"], document["name"])], ensure_ascii=False)
    version = hashlib.sha256(('fundspace-documents-v1:' + manifest).encode()).hexdigest()
    profile = {"id": profile_id, "name": name.strip(), "version": version,
               "text": f"Dokument: {document['name']}\n{document['text']}", "documents": [document]}
    ai.validate_profile_text(profile["text"])
    if not _AI_WORKER_LOCK.acquire(blocking=False):
        raise HTTPException(409, "Bitte warte, bis die Bewertung beendet ist.")
    try:
        core.save_profile_documents(profile, uploads, expected=original)
    finally:
        _AI_WORKER_LOCK.release()
    return _profile_response(profile)


async def _change_profile(name, files, profile_id=None, *, expected_version=None):
    try:
        if not name.strip():
            raise HTTPException(422, "Vereinsname ist erforderlich.")
        original = core.profiles().get(profile_id) if profile_id else None
        if profile_id and not original:
            raise HTTPException(404, "Vereinsprofil nicht gefunden.")
        if original and expected_version is not None and original["version"] != expected_version:
            raise HTTPException(409, "Vereinsprofil geändert. Bitte neu laden.")
        if len(files) != 1:
            raise HTTPException(422, "Wähle genau ein Bewertungs-PDF aus.")
        file = files[0]
        filename = (file.filename or '').replace('\\', '/').split('/')[-1].strip()
        if (not filename or len(filename) > 120 or Path(filename).suffix.lower() != '.pdf'
                or any(ord(c) < 32 or ord(c) == 127 for c in filename)):
            raise HTTPException(422, "Nur PDF-Dateien mit gültigem Dateinamen sind erlaubt.")
        data = await file.read(12 * 1024 * 1024 + 1)
        if len(data) > 12 * 1024 * 1024:
            raise HTTPException(413, "Das PDF ist zu gross. Wähle eine Datei mit höchstens 12 MB.")
        digest = hashlib.sha256(data).hexdigest()
        document = {"id": digest, "name": filename, "text": ai.pdf_text(data)}
        return _save_assessment_pdf(profile_id or uuid.uuid4().hex, name, document, {digest: data}, original)
    except HTTPException:
        raise
    except ai.AIError as exc:
        raise HTTPException(422, str(exc)) from None
    except Exception as exc:
        from fundspace.services.user_messages import explain
        raise HTTPException(400, explain(exc, "profile")) from None


@app.post("/api/profiles")
async def save_profile(name: str = Form(...), file: list[UploadFile] | None = File(None),
                       files: list[UploadFile] | None = File(None)):
    return await _change_profile(name, (file or []) + (files or []))


@app.put("/api/profiles/{profile_id}")
async def update_profile(profile_id: str, name: str = Form(...), file: list[UploadFile] | None = File(None),
                         files: list[UploadFile] | None = File(None), expected_version: str | None = Form(None)):
    return await _change_profile(name, (file or []) + (files or []), profile_id, expected_version=expected_version)


@app.patch("/api/profiles/{profile_id}")
def rename_profile(profile_id: str, payload: dict):
    try:
        original = core.profiles().get(profile_id)
        if not original:
            raise HTTPException(404, "Vereinsprofil nicht gefunden.")
        name = payload.get('name')
        if not isinstance(name, str) or not name.strip():
            raise HTTPException(422, "Vereinsname ist erforderlich.")
        if payload.get('expected_version') != original['version']:
            raise HTTPException(409, "Vereinsprofil geändert. Bitte neu laden.")
        if not _AI_WORKER_LOCK.acquire(blocking=False):
            raise HTTPException(409, "Bitte warte, bis die Bewertung beendet ist.")
        try:
            profile = {**original, 'name': name.strip()}
            core.store().save_profile(profile, expected=original)
        finally:
            _AI_WORKER_LOCK.release()
        return _profile_response(profile)
    except HTTPException:
        raise
    except ai.AIError as exc:
        raise HTTPException(422, str(exc)) from None
    except Exception as exc:
        from fundspace.services.user_messages import explain
        raise HTTPException(400, explain(exc, "profile")) from None


@app.post("/api/profiles/{profile_id}/assessment-pdf")
def select_assessment_pdf(profile_id: str, payload: dict):
    try:
        original = core.profiles().get(profile_id)
        if not original:
            raise HTTPException(404, "Vereinsprofil nicht gefunden.")
        if payload.get("expected_version") != original["version"]:
            raise HTTPException(409, "Vereinsprofil geändert. Bitte neu laden.")
        documents = core.profile_documents(original)
        if len(documents) <= 1:
            raise HTTPException(409, "Dieses Profil benötigt keine PDF-Auswahl.")
        document = next((d for d in documents if d["id"] == payload.get("document_id")), None)
        if document is None:
            raise HTTPException(404, "PDF nicht gefunden.")
        return _save_assessment_pdf(profile_id, original["name"], document, {}, original)
    except HTTPException:
        raise
    except ai.AIError as exc:
        raise HTTPException(422, str(exc)) from None
    except Exception as exc:
        from fundspace.services.user_messages import explain
        raise HTTPException(400, explain(exc, "profile")) from None


def _assessment_selection(job_id, snapshot, profile, mode):
    """Bind the displayed scope to the saved data, profile and provider."""
    model = core.active_model()
    provider = model.get("provider", "ollama")
    candidates = assessment_view.keys(snapshot, profile, mode)
    keys = candidates[:openai_api.MAX_RECORDS] if provider == "openai" else candidates
    selection = [job_id, snapshot["_revision"], profile["id"], profile["version"],
                 mode, model, keys]
    confirmation = hashlib.sha256(json.dumps(selection, sort_keys=True).encode()).hexdigest()
    preview = {"candidates": len(candidates), "to_process": len(keys),
               "not_sent": len(candidates) - len(keys), "provider": provider,
               "model": model["name"], "confirmation": confirmation}
    return preview, keys, model


@app.post("/api/assessments")
@_exclusive_start
def start_assessment(payload: dict):
    job_id, profile_id, mode = payload.get("job_id"), payload.get("profile_id"), payload.get("mode")
    path = _job_path(job_id)
    if not isinstance(profile_id, str):
        raise HTTPException(422, "Wähle ein Vereinsprofil.")
    profile = core.profiles().get(profile_id)
    if not profile:
        raise HTTPException(404, "Vereinsprofil nicht gefunden.")
    if mode not in assessment_view.MODES:
        raise HTTPException(422, "Wähle erneut aus, welche Organisationen bewertet werden sollen.")
    if not _AI_WORKER_LOCK.acquire(blocking=False):
        raise HTTPException(409, "Eine KI-Bewertung läuft bereits.")
    try:
        snapshot = core.state(path)
        preview, keys, model = _assessment_selection(job_id, snapshot, profile, mode)
        if payload.get("confirmation") != preview["confirmation"]:
            raise HTTPException(409, "Auswahl geändert. Bitte prüfe den Bewertungsumfang erneut.")
        if not keys:
            raise HTTPException(422, "Für diese Auswahl gibt es nichts zu bewerten.")
        problem = _profile_problem(profile)
        if problem:
            raise HTTPException(422, problem)
        if preview["provider"] == "openai":
            platform_support.openai_key()
        _AI_WORKER.update(job=job_id, profile=profile_id, error=None, count=len(keys), processed=0)

        def run():
            try:
                current = core.profiles().get(profile_id)
                if not current or current["version"] != profile["version"]:
                    raise ai.AIError("Vereinsprofil geändert. Bewertung abgebrochen.")
                latest = core.state(path)
                if latest["_revision"] != snapshot["_revision"]:
                    raise ai.AIError("Recherche geändert. Bewertung bitte erneut starten.")
                info = model if preview["provider"] == "openai" else ai.model_info()
                failed = ai.run_batch(path, snapshot, keys, current, info,
                                      lambda done, total: _AI_WORKER.update(processed=done, count=total))
                _AI_WORKER["error"] = {"finished": True, "failed": failed, "processed": len(keys)}
            except Exception:
                _AI_WORKER["error"] = {"finished": True, "message": "Bewertung unterbrochen. Gespeicherte Ergebnisse bleiben erhalten."}
            finally:
                _AI_WORKER_LOCK.release()

        thread = threading.Thread(target=run, name="fundspace-assessment", daemon=True)
        _AI_WORKER["thread"] = thread
        thread.start()
    except Exception as exc:
        _AI_WORKER_LOCK.release()
        if isinstance(exc, HTTPException):
            raise
        raise _safe_error(exc, "assessment")
    return {"status": "Läuft", "count": len(keys), "provider": preview["provider"], "model": preview["model"]}


@app.get("/api/assessments/status")
def assessment_status():
    return {"active": bool(_AI_WORKER.get("thread") and _AI_WORKER["thread"].is_alive()),
            "job_id": _AI_WORKER.get("job"), "profile_id": _AI_WORKER.get("profile"),
            "count": _AI_WORKER.get("count", 0), "processed": _AI_WORKER.get("processed", 0),
            "result": _AI_WORKER.get("error")}


@app.get("/api/assessments/preview")
def assessment_preview(job_id: str, profile_id: str, mode: str):
    path = _job_path(job_id)
    if not isinstance(profile_id, str):
        raise HTTPException(422, "Wähle ein Vereinsprofil.")
    profile = core.profiles().get(profile_id)
    if not profile:
        raise HTTPException(404, "Vereinsprofil nicht gefunden.")
    if mode not in assessment_view.MODES:
        raise HTTPException(422, "Wähle erneut aus, welche Organisationen bewertet werden sollen.")
    try:
        snapshot = core.state(path)
        preview, _, _ = _assessment_selection(job_id, snapshot, profile, mode)
        return preview
    except HTTPException:
        raise
    except Exception as exc:
        raise _safe_error(exc, "assessment_preview")


@app.post("/api/settings/provider")
def set_provider(payload: dict):
    provider = payload.get("provider")
    if provider not in {"ollama", "openai"}:
        raise HTTPException(422, "Unbekannter KI-Anbieter.")
    if ai.MODEL_LOCK.locked() or not _AI_WORKER_LOCK.acquire(blocking=False):
        raise HTTPException(409, "Während einer Bewertung kann der Anbieter nicht wechseln.")
    try:
        core.save_ai_provider(provider)
        return {"provider": provider, "model": core.active_model()}
    except Exception as exc:
        raise _safe_error(exc, "settings")
    finally:
        if _AI_WORKER_LOCK.locked():
            _AI_WORKER_LOCK.release()


@app.post("/api/settings/model")
def set_model(payload: dict):
    if not _AI_WORKER_LOCK.acquire(blocking=False):
        raise HTTPException(409, "Während einer Bewertung kann das Modell nicht geändert werden.")
    try:
        model = ai.save_model(payload.get("name"))
        return {"model": model}
    except ai.AIError as exc:
        raise HTTPException(400, str(exc))
    finally:
        _AI_WORKER_LOCK.release()


@app.post("/api/settings/openai-key")
def set_openai_key(payload: dict):
    key = payload.get("key")
    if not isinstance(key, str):
        raise HTTPException(422, "API-Schlüssel fehlt.")
    if not _AI_WORKER_LOCK.acquire(blocking=False):
        raise HTTPException(409, "Während einer Bewertung kann der API-Schlüssel nicht geändert werden.")
    try:
        platform_support.save_openai_key(key)
        return {"saved": True}
    except platform_support.CredentialError as exc:
        raise HTTPException(400, str(exc))
    finally:
        _AI_WORKER_LOCK.release()


@app.post("/api/settings/openai-check")
def check_openai_access():
    if not _AI_WORKER_LOCK.acquire(blocking=False):
        raise HTTPException(409, "Während einer Bewertung kann der Modellzugriff nicht geprüft werden.")
    try:
        openai_api.check_connection()
        return {"ok": True, "model": openai_api.MODEL}
    except ai.AIError as exc:
        raise HTTPException(400, str(exc))
    finally:
        _AI_WORKER_LOCK.release()


@app.delete("/api/settings/openai-key")
def delete_openai_key():
    if not _AI_WORKER_LOCK.acquire(blocking=False):
        raise HTTPException(409, "Während einer Bewertung kann der API-Schlüssel nicht geändert werden.")
    try:
        platform_support.remove_openai_key()
        return {"saved": False}
    except platform_support.CredentialError as exc:
        raise HTTPException(400, str(exc))
    finally:
        _AI_WORKER_LOCK.release()


if _ROOT.is_dir() and (_ROOT / "index.html").exists():
    app.mount("/", StaticFiles(directory=_ROOT, html=True), name="fundspace")
else:
    @app.get("/", include_in_schema=False)
    def frontend_missing():
        return JSONResponse({"detail": "Fundspace-Weboberfläche ist noch nicht gebaut."}, status_code=503)
