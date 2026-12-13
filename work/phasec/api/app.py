"""Offline-only FastAPI proof with synthetic, in-memory SQLite data."""
from io import BytesIO
import sqlite3
import time
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse
from openpyxl import Workbook

db = sqlite3.connect(":memory:", check_same_thread=False)
db.execute("CREATE TABLE orgs (id INTEGER PRIMARY KEY, name TEXT, form TEXT, town TEXT, purpose TEXT, status TEXT, reason TEXT)")
db.executemany("INSERT INTO orgs VALUES (?,?,?,?,?,?,?)",
 ((n, "Beispielorganisation %05d" % n, "Verein", "Thun", "Kultur und Jugend", "Nicht bewertet", "") for n in range(1,10001)))
db.commit()
jobs = {"sample":{"id":"sample","town":"Thun","forms":["Verein"],"count":346,"limit":120,"processed":80,"saved":72,"status":"Pausiert"}}
running = False
app = FastAPI(docs_url=None, redoc_url=None)

@app.middleware("http")
async def local_only(request: Request, call_next):
    host=request.headers.get("host","").split(":")[0]
    if host not in {"127.0.0.1","localhost","testserver"}:
        return JSONResponse({"detail":"Lokaler Zugriff erforderlich."},status_code=403)
    origin=request.headers.get("origin")
    if request.method not in {"GET","HEAD","OPTIONS"} and origin and not origin.startswith(("http://127.0.0.1:","http://localhost:")):
        return JSONResponse({"detail":"Unzulässiger Ursprung."},status_code=403)
    return await call_next(request)

@app.get("/api/researches")
def research_list():
    return list(jobs.values())

@app.get("/api/researches/{job_id}/results")
def results(job_id: str, q: str="", limit: int=100):
    if job_id not in jobs: raise HTTPException(404,"Recherche nicht gefunden.")
    started=time.perf_counter()
    records=db.execute("SELECT id,name,form,town,purpose,status,reason FROM orgs WHERE name LIKE ? ORDER BY name LIMIT ?",("%"+q[:80]+"%",min(max(limit,1),500))).fetchall()
    names=("id","name","form","town","purpose","status","reason")
    return {"rows":[dict(zip(names,row)) for row in records],"elapsed_ms":(time.perf_counter()-started)*1000,"total":db.execute("SELECT count(*) FROM orgs").fetchone()[0]}

@app.post("/api/count")
def count(payload: dict):
    if not payload.get("town_ids") or not payload.get("form_ids"): raise HTTPException(422,"Gemeinde und Rechtsform auswählen.")
    return {"count":346,"coverage":"Simulierte Zählung"}

@app.post("/api/researches")
def start(payload: dict):
    if not payload.get("confirmation_id") or not payload.get("town_ids") or not payload.get("form_ids"): raise HTTPException(422,"Bestätigte Kriterien erforderlich.")
    global running
    if running: raise HTTPException(409,"Eine Recherche läuft bereits.")
    running=True
    jobs["sample"]["status"]="Läuft"
    return {"id":"sample","status":"Läuft"}

@app.post("/api/researches/{job_id}/pause")
def pause(job_id: str):
    global running
    if job_id not in jobs: raise HTTPException(404,"Recherche nicht gefunden.")
    running=False; jobs[job_id]["status"]="Pausiert"
    return {"status":"Pausiert"}

@app.post("/api/researches/{job_id}/resume")
def resume(job_id: str):
    global running
    if job_id not in jobs or running: raise HTTPException(409,"Fortsetzung ist gerade nicht möglich.")
    running=True; jobs[job_id]["status"]="Läuft"
    return {"status":"Läuft"}

@app.get("/api/researches/{job_id}/export")
def export(job_id: str):
    if job_id not in jobs: raise HTTPException(404,"Recherche nicht gefunden.")
    book=Workbook(); sheet=book.active
    sheet.append(["Organisation","Rechtsform / Typ","Ort","Zweck / Tätigkeit","Bewertung","Begründung"])
    sheet.append(["Beispielorganisation","Verein","Thun","Kultur und Jugend","Nicht bewertet",""])
    data=BytesIO(); book.save(data); data.seek(0)
    return StreamingResponse(data,media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",headers={"Content-Disposition":'attachment; filename="Registerliste_Teilstand.xlsx"'})
