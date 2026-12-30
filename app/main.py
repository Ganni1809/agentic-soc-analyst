from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .core import *

app = FastAPI(title='Agentic SOC Analyst', version="0.1.0")

@app.get("/health")
def health():
    return {"status": "ok"}

from typing import Literal
class Event(BaseModel):
    id: str = Field(min_length=1,max_length=100)
    kind: Literal["login_failed","login_success","outbound_anomaly","other"]
    actor: str = Field(min_length=1,max_length=100)
    source: str = Field(min_length=1,max_length=100)
class Triage(BaseModel):
    events: list[Event] = Field(max_length=1000)
    approved: bool = False
@app.post("/triage")
def submit(req: Triage):
    try: return triage([x.model_dump() for x in req.events],req.approved)
    except ValueError as exc: raise HTTPException(400,str(exc))
