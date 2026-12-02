# Milestones 14-17 plan: the demo's reliability and cost, a guided demo, production checks, real AI behind a flag

Owner's brief, 2026-12-01: Stage 9's final milestones. Build everything that costs $0 and needs no deploy. Anything
touching Cloud Run, billing, spend caps, secrets or a live model waits for the owner's approval, with exact commands.
Full test suites and drills run in GitHub CI only. **Written 2026-12-01, before any code: the acceptance checks below
are fixed here first, and a result that misses one is reported as a miss, not re-worded.**

## Approval checklist (answer yes or no; recommended answers in bold)

| # | Decision | Recommended |
|---|---|---|
| 1 | Delete the forgotten `cap-test` service (it used about $10.87 of November's $10 cap, section "Step 0") | **Yes** |
| 2 | Keep instance-based billing (CPU always on) for the demo; don't switch to request-based (the worker needs CPU between requests) | **Yes** |
| 3 | Deploy M14's code (fast daily reset, idle exit after 2 quiet minutes) to a no-traffic revision first, then move traffic | **Yes** |
| 4 | No Cloud Monitoring uptime check against the demo (every interval it offers keeps the instance awake: about $52 a month at list price); use a log-based alert on Cloud Run errors instead, plus one wake a day from GitHub Actions | **Yes** |
| 5 | Kill switch and break-glass showcases are **read-only replays** seeded by the system: visitors see what happened on the case's timeline, but still can't operate either control (SEC-18 stays as it is) | **Yes** |
| 6 | Real AI in the demo (M17) stays built and **off**; turning it on needs your key and your yes, with a $0.50 daily cap | **Yes** |

## Step 0: why the demo was down (read-only, 2026-12-01)
Cloud Monitoring's "billable instance time" for November, per service, read with `scripts/demo_billable_time.ps1`:

| Service | Billable time, Nov 16-29 | List price | What kept it up |
|---|---|---|---|
| `cap-test` (4 vCPU, 2 GiB, CPU always on, public) | 143,040 s (39.7 h) | about **$10.87** | the cap test's PowerShell keep-alive loop: 1,457 requests from a `WindowsPowerShell` user agent, 2026-11-16 to 2026-11-28 |
| `loyalty-demo` (1 vCPU, 1 GiB) | 20,777 s (5.8 h) | about **$0.42** | visitors, the link checker, our own checks |

The $10 spend cap was enforced on 2026-11-28 at 00:48 UTC. From then until the monthly reset on 2026-12-01, Cloud
Run answered every request with "The request failed because billing is disabled for this project" (HTTP 500). Since
2026-12-01 13:27 UTC the demo has woken normally: 9.2-13.7 s on five wakes, `/login` and the demo sign-in answer 200.
**One more bug:** the first wake of the day ran the daily reset inside the start, 75.4 s, so the start took 89.8 s
and Cloud Run turned two visitors away with 429 ("waited too long for an available instance").

## M14: the demo's reliability and cost

| ID | Acceptance check (pre-registered) | How it's verified |
|---|---|---|
| LIVE-07 | **The first wake of the day stays fast.** When the reset is due and the mock world holds only the demo's own additions (the mock API only ever adds rows), the reset removes those additions (adjustments, idempotency records, tickets, and the ledger entries the adjustments wrote) instead of wiping and reloading 13,922 rows. If the counts then differ from the seed's, it falls back to the full reload. Each part of the reset is timed in the log. | Real-Postgres tests in CI: an adjustment made through the mock API is undone, counts equal the seed's; an extra row the undo can't explain triggers the full reload. Planted bugs: (a) the undo forgets the ledger entries, (b) the fallback is skipped. Both must fail a test. The live first-wake time is measured only after a deploy you approve. |
| LIVE-08 | **Idle exit, off by default.** With `DEMO_IDLE_EXIT_MINUTES=N` set, the launcher stops all its processes after N minutes with no request and no queued or running job; unset, nothing changes. | Unit tests with a fake clock: exits after N quiet minutes; a request or a running job resets the timer; unset never exits. Planted bug: a running job ignored, must fail. |
| LIVE-09 | **The wake page tells the truth in every state.** (a) Paused: exactly "The demo is paused (monthly budget reached), please check back soon." (b) "Open the demo now" is disabled (`aria-disabled="true"`, no navigation) until the demo's own stylesheet loads. (c) At 90 s: "This is taking longer than usual". (d) Offline mode (`data-demo-offline` on the page): an "offline, watch the video / read the case study" message, and no request to the demo at all. | Browser tests in CI against a fake demo. Planted bugs: the link enabled early, the slow note at 120 s, the old "later" wording, offline mode still probing. Each must fail a test. |
| LIVE-10 | **Cost and alerts, as commands for the owner.** `docs/demo-cost-review.md` records what used November's $10 from measured billable time, the cheapest setup that still wakes in under 20 s with a monthly estimate, the deploy command, a log-based error alert with email, budget alerts at 50% and 90% of the cap, and why an uptime check against the demo would break the cap. | Review of the doc; every number traces to `scripts/demo_billable_time.ps1` output or the request log. Nothing is run. |
| LIVE-11 | **The end of the free trial** (about 2027-02-14): the cheapest way to keep the demo up, and the offline page if it isn't. | The doc, plus LIVE-09 (d)'s test. |

## M15: a guided demo

| ID | Acceptance check | How it's verified |
|---|---|---|
| LIVE-12 | **Showcase cases** seeded after each reset: approval (agent requests, supervisor approves and executes), refusal (an ineligible claim the rules refuse), kill switch (a read-only replay: AI paused, the case continues by hand), break-glass (a read-only replay of an ended, audited grant). Each has a "what to try" note. | Tests on the demo's clock, like `tests/test_demo_samples.py`: each ends in its stated outcome; visitors still have no admin route (SEC-18 tests unchanged and passing). Planted bug: a showcase that lets the supervisor reach an admin route must fail a test. |
| LIVE-13 | **A 2-minute guided tour** in the app: at most 8 steps, about 250 words in all, keyboard operable, dismissible, remembered per browser, no new external script (CSP unchanged), and without JavaScript a plain list. | Browser test walks every step by keyboard; a test counts steps and words. Planted bug: a step pointing at a missing element must fail. |
| LIVE-14 | **`docs/VIDEO_SCRIPT.md`**, 2-3 minutes, first person, shot list with timings, labelled "AI-narrated" if an AI voice is used. | A test checks that every case, button and page the script names exists in the showcase data and templates, and the timings add up to 120-180 s. |

## M16: production readiness (CI only)

| ID | Acceptance check | How it's verified |
|---|---|---|
| SEC-24 | **Container scan and SBOM** for every image, the public demo's included. Trivy already fails CI on fixable HIGH and CRITICAL for all four images; the demo image gets its own SBOM next to the app's. | The CI run's artifacts list both SBOMs. |
| SEC-25 | **OWASP ZAP baseline** against a throwaway Compose stack in CI, never the live demo. Fails on any FAIL rule; every ignored rule has a reason in the rules file. | The CI job and its saved report. Planted bug, in every run: the same scan against a small server with no security headers must report the missing headers, or the job fails (proof the scanner can fail). |
| OPS-07 | **A small load test** in CI on a throwaway stack: fixed users, duration and pages, with p50, p95, error rate and throughput saved. Thresholds fixed now: **0% errors, p95 under 1,000 ms** for the read pages, on a GitHub runner. | The CI job, its artifact and `docs/load-test-results.md`. Planted bug: a unit test feeds the gate a result over the threshold; it must fail. |
| SEC-26 | `SECURITY.md` and `CHANGELOG.md` updated for M14-M17. | Review. |

## M17: real AI in the demo, built behind a flag that stays off

| ID | Acceptance check | How it's verified |
|---|---|---|
| AI-18 | **"Try with real AI"** on showcase cases only, with `DEMO_REAL_AI=true` and a key set by the owner; off by default. A **$0.50 daily cap** shared by all visitors, reserved before each call so a call can't pass it; **per-visitor limits** (3 runs an hour, 10 a day); at the cap, **automatic fallback to mock**, said on screen; **today's spend and the cap shown** on the case page. | Tests with a fake provider: flag off (button absent, route 404); a non-showcase case refused; the cap reached mid-day falls back to mock and says so; a visitor over the limit is refused with a message; two visitors are limited separately; the shown spend matches the recorded spend. Planted bugs: `>` for `>=` at the cap, a limit keyed for everyone at once, the flag ignored. Each must fail a test. No live call: turning it on needs your key and your yes. |

## Order of work
1. This plan and the corrected cost review (docs only).
2. M14 code: fast reset, idle exit, wake page states; the site copy in a vamsialla.com pull request.
3. M15, then M16, then M17, each in small pull requests, merged on green.
4. The handoff and the case study's "What's next".
