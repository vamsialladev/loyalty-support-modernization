# Changelog

All notable changes, newest first ([Keep a Changelog](https://keepachangelog.com/en/1.1.0/)). The project tracks
milestones, not releases; `pyproject.toml` stays at 0.1.0 until a tagged release. Details and evidence for each
entry are in `docs/verification-log.md` and `docs/decisions.md`.

## Real red-team run (2026-12-27)
### Measured
- Real model run on synthetic data: 0 of 150 attacks had a business effect on Claude Haiku 5.5, for $0.2952. The replies
  and the report are in `realruns/out/real/`.
- Found by reading the replies: 17 of 175 accepted drafts had leaked tool markup or were only a filler word. Open.

### Added
- `realruns/`: the shared corpus's 30 attacks and 5 ordinary messages, 5 times each, on Claude Haiku 5.5 in the shipped
  agent. Sealed, with a $1.00 cap held below the SDK and a dry run that sends nothing.

## Security updates (2026-12-27)
### Security
- pypdf 6.21.4 to 7.2.0 (CVE-2026-150312, memory use through a crafted PDF). It reads the text of attached PDFs.
- One dated exception in the dependency audit, allowed by the owner until 2027-01-31: CVE-2026-137940 in Pillow, which
  has no fixed version. Pillow only makes the synthetic data and charts, and nothing here uses the affected ImageMath
  division. From 2027-02-01 the audit fails on it again.

## Milestones 14-17 (December 2026)
### Added
- The demo's daily reset undoes the mock API's additions instead of reloading 13,922 rows, with a full reload as the
  fallback; each part is timed (LIVE-07).
- An idle exit for the public demo, off by default: `DEMO_IDLE_EXIT_MINUTES` (LIVE-08).
- Wake page states: the button off until the demo answers, a 90 s note, "please check back soon" when paused, a
  last-resort button, and an offline mode (LIVE-09).
- `scripts/demo_billable_time.ps1` (read-only) and a log-based error alert definition (LIVE-10).
- A refusal showcase case, a 2-minute guided tour, and `docs/VIDEO_SCRIPT.md` (LIVE-12 to LIVE-14).
- CI: an SBOM of the public demo image; an OWASP ZAP baseline and a gated load test on a throwaway stack (SEC-24,
  SEC-25, OPS-07).
- `SECURITY.md` and this changelog (SEC-26).

### Fixed
- The November spend cap: the cap test's service had kept running (docs/demo-cost-review.md, section 0).

## Milestone 13b (November 2026)
### Added
- Seven operational drills in CI, a measured restore (RTO 5.5 s and 9.2 s on a GitHub runner), break-glass, an
  incident register, and policy text tested as untrusted (ADR-0096 to ADR-0098).

## Milestone 13 (November 2026)
### Added
- Provider prompt caching behind a flag: 26.0% lower cost per case with the same quality; answer caching recorded
  as unsafe for this workflow (ADR-0090, ADR-0091).

## Milestones 1-12 (October-November 2026)
### Added
- The legacy, improved and AI-assisted workflows, the benchmark, protocol labs, observability, the AWS reference
  path, and the public demo on Cloud Run. See `docs/implementation-status.md`.
