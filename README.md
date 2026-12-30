# Agentic SOC Analyst

Defensive, read-only incident triage workflow over synthetic authentication and network telemetry. Explicit agent stages, evidence-linked findings and approval-gated recommendations.

> Local reference implementation using synthetic data and deterministic components. Production deployment requires additional controls and validation.

## Architecture

```mermaid
flowchart TD
 E[Alert and events] --> N[Normalize]
 N --> A[Authentication analyst]
 N --> B[Network analyst]
 A --> C[Correlate evidence]
 B --> C
 C --> D[Incident report]
 D --> H[Human approval gate]
 H --> R[Recommendation only]
```

See [architecture notes](docs/architecture.md) for design choices, limitations and extension points.

## Quick start

Requires Python 3.11 or 3.12.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs for interactive API documentation. All sample inputs are synthetic.

### Example

POST `/triage` with this JSON using Swagger UI:

```json
{
  "events": [
    {
      "id": "e1",
      "kind": "login_failed",
      "actor": "demo-user",
      "source": "192.0.2.20"
    },
    {
      "id": "e2",
      "kind": "login_failed",
      "actor": "demo-user",
      "source": "192.0.2.20"
    },
    {
      "id": "e3",
      "kind": "login_failed",
      "actor": "demo-user",
      "source": "192.0.2.20"
    }
  ]
}
```

### Docker

```bash
docker compose up --build
```

Open http://127.0.0.1:8000/docs. Stop with `docker compose down`.

## Engineering notes

- Independent read-only analysts correlate repeated login failures and unusual outbound events.
- Reports include event IDs, confidence limitations and MITRE ATT&CK technique labels as hypotheses, not confirmed attribution.
- An authenticated analyst token is required to approve. Approval only releases a textual recommendation; no network access, endpoint isolation or other disruptive action exists.
- Offline rule-based agent stages are explicit Python functions. Extension: LangGraph, SIEM connector, persistent case store and an LLM report composer with evidence validation.

## Repository layout

- `app/`: application and service logic
- `data/`: synthetic fixtures
- `tests/`: unit and API tests
- `docs/`: architecture and limitations
- `.github/workflows/ci.yml`: test workflow
- `Dockerfile`, `compose.yaml`: reproducible container entry point

No API keys are required for the default mode. Do not commit real secrets, private documents or production telemetry.


## Security and deployment

See [SECURITY.md](SECURITY.md) before running outside localhost. Request size, schema validation and response headers are enforced by the application. Set `PORTFOLIO_API_TOKEN` for authenticated API access (send `Authorization: Bearer <token>`), and `PORTFOLIO_ANALYST_TOKEN` for privileged actions (send via `X-Portfolio-Analyst-Token`). Use distinct random values of at least 32 characters. Do not expose the local demo to untrusted networks. Docker Compose uses reduced privileges and resource limits.
