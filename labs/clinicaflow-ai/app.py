from datetime import date,timedelta,datetime,timezone
from pathlib import Path
import sqlite3
import os
import time
from contextlib import closing
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict
from typing import Literal

BASE=Path(__file__).parent
SERVICES={"general":"Consulta general administrativa","control":"Control administrativo"}
FAQ={"hours":"Horario de ejemplo: lunes a viernes, 8:00 a. m. a 5:00 p. m.",
     "services":"Servicios ficticios: consulta general y control. No ofrecemos orientación médica por chat.",
     "booking":"Selecciona Agendar, elige servicio y horario disponible. No se requieren datos personales.",
     "human":"Derivamos tu solicitud a una persona; no ingreses datos sensibles."}
def connect(path):
    db=sqlite3.connect(path,timeout=5)
    db.row_factory=sqlite3.Row
    db.executescript("""
      CREATE TABLE IF NOT EXISTS appointments(id INTEGER PRIMARY KEY, service TEXT, day TEXT, slot TEXT, UNIQUE(day,slot));
      CREATE TABLE IF NOT EXISTS handoffs(id INTEGER PRIMARY KEY, reason TEXT, state TEXT DEFAULT 'pending');
      CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, kind TEXT, elapsed_ms REAL, created TEXT);
    """)
    return db

class Intent(BaseModel):
    model_config=ConfigDict(extra="forbid")
    intent:Literal["hours","services","booking","human","medical","other"]

class Booking(BaseModel):
    model_config=ConfigDict(extra="forbid")
    service:Literal["general","control"]
    day:date
    slot:Literal["08:00","09:00","10:00","14:00","15:00"]

def create_app(path=None):
    path=path or os.environ.get("CLINICAFLOW_DB",str(BASE/"demo.sqlite"))
    app=FastAPI(title="ClínicaFlow AI · demo")
    def event(db,kind,start):
        db.execute("INSERT INTO events(kind,elapsed_ms,created) VALUES (?,?,?)",
                   (kind,round((time.perf_counter()-start)*1000,3),datetime.now(timezone.utc).isoformat()))
    @app.get("/")
    def index():
        return FileResponse(BASE/"index.html")
    @app.get("/health")
    def health():
        return {"status":"ok","mode":"synthetic"}
    @app.get("/api/slots")
    def slots():
        dates=[(date.today()+timedelta(days=d)).isoformat() for d in range(1,15) if (date.today()+timedelta(days=d)).weekday()<5]
        grid=[{"day":day,"slot":slot} for day in dates for slot in ("08:00","09:00","10:00","14:00","15:00")]
        with closing(connect(path)) as db:
            booked={(r["day"],r["slot"]) for r in db.execute("SELECT day,slot FROM appointments")}
        return {"slots":[s for s in grid if (s["day"],s["slot"]) not in booked],"services":SERVICES}
    @app.post("/api/chat")
    def chat(req:Intent):
        start=time.perf_counter()
        kind=req.intent
        with closing(connect(path)) as db, db:
            if kind in {"medical","human","other"}:
                reason={"medical":"orientación médica fuera de alcance","human":"solicitud de persona","other":"consulta administrativa no prevista"}[kind]
                ticket=db.execute("INSERT INTO handoffs(reason) VALUES (?)",(reason,)).lastrowid
                response={"message":"No puedo orientar sobre salud ni atender consultas abiertas. Si hay una urgencia, busca asistencia médica inmediata. Solicitud de revisión humana registrada.", "handoff":ticket}
                if kind=="human" or kind=="other":
                    response["message"]="Solicitud de atención humana registrada. No incluyas información personal ni clínica."
                event(db,"handoff",start)
                return response
            event(db,"faq",start)
            return {"message":FAQ[kind]}
    @app.post("/api/book",status_code=201)
    def book(req:Booking):
        start=time.perf_counter()
        if not date.today()<req.day<=date.today()+timedelta(days=14) or req.day.weekday()>=5:
            raise HTTPException(422,"Fecha no disponible")
        with closing(connect(path)) as db:
            try:
                with db:
                    booking=db.execute("INSERT INTO appointments(service,day,slot) VALUES (?,?,?)",
                        (req.service,req.day.isoformat(),req.slot)).lastrowid
                    event(db,"booking",start)
            except sqlite3.IntegrityError:
                raise HTTPException(409,"Horario ya reservado")
        return {"booking":booking,"message":"Reserva ficticia confirmada","day":req.day.isoformat(),"slot":req.slot}
    @app.get("/api/dashboard")
    def dashboard():
        with closing(connect(path)) as db:
            counts={r["kind"]:r["n"] for r in db.execute("SELECT kind,COUNT(*) n FROM events GROUP BY kind")}
            avg=db.execute("SELECT AVG(elapsed_ms) FROM events").fetchone()[0]
            queue=[dict(r) for r in db.execute("SELECT id,reason,state FROM handoffs ORDER BY id DESC LIMIT 20")]
            appointments=[dict(r) for r in db.execute("SELECT id,service,day,slot FROM appointments ORDER BY day,slot LIMIT 20")]
            pending=db.execute("SELECT COUNT(*) FROM handoffs WHERE state='pending'").fetchone()[0]
        return {"requests":sum(counts.values()),"counts":counts,"mean_processing_ms":round(avg,2) if avg is not None else None,
                "pending":pending,"queue":queue,"appointments":appointments}
    @app.post("/api/handoffs/{ticket}/resolve")
    def resolve(ticket:int):
        with closing(connect(path)) as db, db:
            cur=db.execute("UPDATE handoffs SET state='resolved' WHERE id=? AND state='pending'",(ticket,))
            if not cur.rowcount:
                raise HTTPException(409,"No existe solicitud pendiente")
        return {"resolved":ticket}
    return app

app=create_app()
