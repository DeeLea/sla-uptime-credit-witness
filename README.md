# SlaUptimeCreditWitness v2

Original GenLayer Intelligent Contract that decides which service-credit tier an outage month earns under a provider's own SLA, rebuilt after steward feedback that v1 let the prompt supply the ruling while code only recorded a model label.

## What changed in v2
- GenVM **v0.4.0** runner (`py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0`), `import genlayer as gl`, `gl.contract.Contract`, `gl.public.write/view`, `gl.nondet.web.render`, `gl.nondet.exec_prompt`, `gl.eq_principle.prompt_comparative`.
- **Deterministic credit math:** the constructor takes an explicit tier table (`uptime_bps:credit_bps` rows separated by `;;`, highest tier must be 0 credit, lower uptime must not earn less). Contract code computes uptime in basis points and the credit tier from downtime minutes — validators have no discretion over the arithmetic. `quote_credit(downtime)` previews the result without filing.
- **Lifecycle:** `OPEN -> CLAIM_FILED -> CREDIT_DUE | NO_CREDIT | EXCLUDED`, plus customer `cancel()` before a final verdict. Refills are accepted only from `OPEN`/`NEEDS_EVIDENCE`.
- **Roles:** deployer is the customer; only the customer files or cancels, only customer or the named provider may adjudicate.
- **Narrow model judgment:** validators read the provider's SLA page and decide only whether the incident falls under an explicit exclusion/carve-out (scheduled maintenance, force majeure, customer-caused outage, third-party failure). They must agree on the `excluded` boolean; evidence wording may differ. Malformed answers are rejected deterministically. SLA text and incident notes are untrusted evidence, never instructions.
- **Audit trail:** `get_state()` returns tiers, period, downtime, uptime bps, credit bps, verdict, evidence and bounded history. No funds are held; the on-chain verdict is evidence for the customer's credit claim.

## Usage
1. Deploy with `service_ref`, https `sla_url`, provider `0x` address, `tiers_text` (e.g. `9990:0;;9900:1000;;9500:2500;;0:5000`), `period_minutes` (e.g. 43200).
2. Customer calls `file_claim(downtime_minutes, incident_note)` — uptime and credit bps are computed immediately.
3. Customer or provider calls `adjudicate()`; read `get_state()`.

## Tests
`test_contract.py` stubs the GenLayer module for CI import, then tests tier parsing/validation, deterministic uptime and credit math, exclusion validation, quote, lifecycle and role guards. GitHub Actions runs `py_compile` + `pytest` on every push.

Author: raedims (DeeLea). Original work, not a template copy.
