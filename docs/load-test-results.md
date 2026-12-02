# Readiness results: ZAP baseline and the CI load test (Milestone 16)

From the first run of `.github/workflows/readiness.yml`, run 46800247641 on PR #126 (2026-12-02 UTC), on a
throwaway Compose stack on a GitHub runner. Mock customer API, mock AI, synthetic data: **not production capacity**,
and never the live demo. Thresholds were fixed in `docs/m14-m17-plan.md` before this run. The full reports are the
run's artifact `readiness-46800247641`.

## Load test (OPS-07): PASS
4 virtual agents and 1 virtual supervisor for 60 s (`scripts/load_test.py --stages ci:4:1:60`), gated by
`scripts/load_gate.py`.

| Check | Threshold | Result |
|---|---|---|
| API errors | 0 | **0 of 1,552** |
| `GET /api/v1/cases/{id}` p95 | under 1,000 ms | 78 ms (669 requests) |
| `GET /queue` p95 | under 1,000 ms | 85 ms (275 requests) |
| `GET /approvals` p95 | under 1,000 ms | 73 ms (29 requests) |
| `GET /metrics` p95 | under 1,000 ms | 190 ms (29 requests) |
| Investigation, start to result | reported, not gated | p95 1.6 s (275 investigations) |

## OWASP ZAP baseline (SEC-25): PASS
- **Planted check:** the same scan against a bare server with no security headers failed it, as it must: missing
  anti-clickjacking header (10020), `X-Content-Type-Options` (10021) and CSP (10038).
- **Against the app** (`/login` and what the spider reached): **0 FAIL, 6 WARN, 62 PASS.**

| Warning (not gated) | What it is here | Next |
|---|---|---|
| Permissions Policy header not set (10063) | No `Permissions-Policy` header | Backlog: add one; the app uses no camera, microphone or location |
| Cross-Origin-Embedder-Policy missing (90004) | No COEP header | Backlog, with 10063 |
| Non-storable content (10049) | `Cache-Control: no-store` on pages, on purpose | None: the app keeps case pages out of caches |
| Dangerous JS functions (10110) | Found in the vendored htmx file | None: htmx runs with `allowEval: false` and `allowScriptTags: false` |
| Authentication request identified (10111) | The sign-in form | Informational |
| Session management response identified (10112) | The session cookie | Informational |
