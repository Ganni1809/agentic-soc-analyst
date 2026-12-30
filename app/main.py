from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field, ConfigDict
from .core import triage
from .security import configure_security, require_analyst

app = FastAPI(title="Agentic SOC Analyst", version="0.2.0")

configure_security(app, body_limit=1000000)


@app.get("/health")
def health():
    return {"status": "ok"}


from typing import Literal


class Event(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1, max_length=100)
    kind: Literal["login_failed", "login_success", "outbound_anomaly", "other"]
    actor: str = Field(min_length=1, max_length=100)
    source: str = Field(min_length=1, max_length=100)


class Triage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    events: list[Event] = Field(max_length=1000)
    approved: bool = False


@app.post("/triage")
def submit(req: Triage, request: Request):
    if req.approved:
        require_analyst(request)
    try:
        return triage([x.model_dump() for x in req.events], req.approved)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
