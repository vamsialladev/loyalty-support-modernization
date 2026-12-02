# Security

Loyalty Support Modernization is an independent portfolio simulation: a fictional hotel group, synthetic data, and a
public demo with mock AI. No real customer data exists anywhere in it.

## Reporting a problem
Email vamsialla.dev@gmail.com with "security" in the subject. Please don't open a public issue for a vulnerability.
I aim to answer within 7 days. Only the latest `main` is supported.

## Threat model, in short
The full model is `security/threat-model.md`; controls and their tests are in `security/control-matrix.md`.

| Asset | Main threats | Controls |
|---|---|---|
| Points adjustments (money-like) | A forged or replayed posting; a model deciding an amount | Deterministic rules decide eligibility and amounts; a second person approves; idempotency keys; the kill switch stops new submissions (ADR-0061) |
| Member and case data (synthetic) | Disclosure through logs, prompts or the UI | Redaction before logging and before the model; tools scoped to the member; CSP, escaping and `X-Frame-Options: DENY` |
| Accounts and sessions | Shared passwords, stolen sessions, lingering access | No shared admin in the public demo (SEC-18); HttpOnly, SameSite cookies; sessions, tokens and break-glass grants end after a restore (ADR-0096) |
| The public demo's budget | Runaway cost | One Cloud Run instance at most, mock AI, a $10 spend cap; real AI only behind a flag with a $0.50 daily cap (Milestone 17, off) |
| The build | A compromised dependency or image | Locked versions (`uv.lock`), Dependabot, pinned actions and images, Trivy on every image, SBOMs, gitleaks on the full history |

## OWASP Top 10 for LLM applications (2025)

| Risk | How this repo handles it |
|---|---|
| LLM01 Prompt injection | Contained, not prevented: request text, policy prose and tool results are data; nothing a model says decides anything; tests check business effects, including policy text that carries instructions (SEC-21, ADR-0098) |
| LLM02 Sensitive information disclosure | Redaction, minimal fields, tools scoped to the member, no secrets in prompts |
| LLM03 Supply chain | Locked versions, `pip-audit`, Dependabot, pinned model IDs, Trivy and SBOMs in CI |
| LLM04 Data and model poisoning | Policies publish through checks and a second administrator (ADR-0098); no training on case data |
| LLM05 Improper output handling | Schema validation, then Jinja escaping and a strict CSP |
| LLM06 Excessive agency | Read-only tools; no write tool; a person approves every adjustment |
| LLM07 System prompt leakage | The prompt holds no secret; it is assumed to leak |
| LLM08 Vector and embedding weaknesses | No vectors or embeddings are used |
| LLM09 Misinformation | The rules' result comes first; actions, amounts and citations are validated; a person decides |
| LLM10 Unbounded consumption | Turn, call, deadline and spend limits; rate limits; the public demo's daily case cap |

## What CI checks on every pull request
Lint, types and tests with coverage; real-Postgres and browser tests; the release gate for prompt, model and AI
changes; Trivy on all four images and on the infrastructure code; SBOMs of the app and demo images; a secret scan of
the full history; and (Milestone 16) an **OWASP ZAP baseline** and a **small load test** against a throwaway stack,
never the live demo (`.github/workflows/readiness.yml`).

## Secrets
Secrets live only in `.env` (git-ignored) or Google Secret Manager for the demo. Readiness is checked with
`python -m app.preflight --profile <name>`, which never prints a value. The public demo holds no model key.
