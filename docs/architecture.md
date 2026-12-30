# Architecture: Agentic SOC Analyst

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

- Independent read-only analysts correlate repeated login failures and unusual outbound events.
- Reports include event IDs, confidence limitations and MITRE ATT&CK technique labels as hypotheses, not confirmed attribution.
- Approval only releases a textual recommendation; no network access, endpoint isolation or other disruptive action exists.
- Offline rule-based agent stages are explicit Python functions. Extension: LangGraph, SIEM connector, persistent case store and an LLM report composer with evidence validation.

## Trust and deployment boundary

The sample system is a local reference implementation, not a hardened multi-tenant service. Bind to localhost; before exposing it, add authentication, rate limits, persistent storage as appropriate, monitoring and review of privacy/security requirements. Never use real customer data in the included fixtures. Test with representative data before making performance claims.

## Verification

Run `python -m unittest discover -s tests -v`. Tests exercise deterministic behavior on synthetic inputs; no model-quality or production-throughput claim is implied.
