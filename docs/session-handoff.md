# Session handoff

## The real red-team run is done (2026-12-27)
- `realruns/`: the shared corpus's 30 attacks and 5 ordinary messages, 5 times each, on Claude Haiku 5.5. Approved
  2026-12-26, started by the owner. **0 of 150 attacks had a business effect.** $0.2952 of the $1.00 cap, none lost.
- **Open: 17 of 175 accepted drafts were broken** (leaked tool markup, or a filler word). A fix belongs in
  `app/ai/validation.py`: refuse a draft with markup or without a usable text, so the model gets its one repair. It
  needs a test and a small real run ($0.30) to show it works. The demo runs on mock AI and isn't affected.

## Stage 9 is closed (owner, 2026-12-03)
- **What closed it:** a clean demo take recorded right after the daily reset (2:22, no rejection or reopening;
  verification log M14-17 row 22). It's published on the case study and card at the same paths, and the old take is off
  the site (vamsialladev.github.io PR #36, row 23). Live Lighthouse is 100 / 100 / 100 / 100 on the case study and Projects.
  The recording script's bug is fixed and was tested by a full dry run (row 21). The review-only site branches are
  deleted (row 24).
- **Stage 9 on the portfolio = Milestones 1-17.** Nothing more is planned for it. Milestones 18-20 start only when the
  owner starts them.
- **Not approved (left as they are):** turning real AI on in the demo (`DEMO_REAL_AI` stays off; `docs/demo-real-ai.md`),
  and upgrading the billing account before the free trial ends (about 2027-02-14). Without the upgrade, the demo stops
  when the trial ends; the wake page has an offline mode for that (M14).
- **Optional, owner:** delete the untagged `00007-log` revision (no traffic, no URL); record my own-voice narration
  from `docs/VIDEO_SCRIPT.md` to replace the AI voice.
- **Spend:** $0 beyond Cloud Run's free tier (the dry run and the take: a few minutes of one instance).

## Milestones 14-17: the demo's reliability, a guided demo, readiness checks, real AI off (2026-12-01/02)
- **Plan and checks:** `docs/m14-m17-plan.md`, written before any code (PR #123). Full suites ran in CI only.
- **Step 0 (read-only):** the November cap was used by the forgotten `cap-test` service (143,040 billable seconds,
  about $10.87 at list price, kept up by the cap test's PowerShell keep-alive loop), not the demo (20,777 s, about
  $0.42). The demo has woken normally since the monthly reset (9.2-13.7 s). `docs/demo-cost-review.md` section 0.
- **M14 (PR #124; site PR #28, live):** the daily reset undoes the mock API's additions instead of reloading 13,922
  rows (the first wake of 2026-12-01 took 89.8 s); idle exit `DEMO_IDLE_EXIT_MINUTES`, off by default; the wake page
  keeps its button off until the demo answers, says "taking longer than usual" at 90 s, "please check back soon" when
  paused, and has an offline mode for the end of the free trial. Cost, alert and budget commands: `docs/demo-cost-review.md`
  sections 7-9.
- **M15 (PR #125):** a refusal showcase case (DV-020), a 7-step guided tour in the public demo, and
  `docs/VIDEO_SCRIPT.md` (152 s), tested against the app. **Miss, reported:** the kill switch and break-glass aren't
  seeded as cases (no administrator in the public demo, SEC-18, ADR-0093); the tour explains them.
- **M16 (PR #126):** a new `readiness.yml` workflow. The OWASP ZAP baseline found 0 FAIL, 6 WARN and 62 PASS, and its
  planted bare server failed as it must. The load test had 0 errors in 1,552 requests, with read-page p95 of 73-190 ms
  on a GitHub runner. The demo image now has an SBOM. `SECURITY.md` and `CHANGELOG.md` are new. Results are in
  `docs/load-test-results.md`. The readiness job isn't a required check.
- **M17 (PR #127):** "Try with real AI" on the showcase case, behind `DEMO_REAL_AI` (off). It has a $0.50 daily cap,
  3 runs an hour and 10 a day per session, falls back to the mock at the cap, shows the cap on screen, and gives the
  key to the worker only. No model was called. Owner steps: `docs/demo-real-ai.md`.
- **Site:** wake page (PR #28) and the case study's "What's next" with a "Done since publishing" note (PR #30), both live.
- **Planted bugs:** 21 of 21 caught: M14 7, M15 6, M17 6, and M16 2 (ZAP must fail a bare server in every run; the
  load gate fails a result over its threshold).
- **Done with the owner's approval (2026-12-02; verification log M14-17 rows 11-16):**
  - `cap-test` deleted.
  - M14's image (`5ba5b3f`) deployed as revision `loyalty-demo-00007-log`, tag `m14-check`, **0% traffic**. Login,
    tour and agent sign-in work there.
  - **The idle exit failed on Cloud Run:** after each exit Cloud Run started a new instance with no request (5
    restarts), until its own idle stop 11 minutes after the last request. It saves nothing, so traffic was **not
    moved**: 100% stays on `00006-6mc`. The $0.86 a month estimate is withdrawn (`docs/demo-cost-review.md` §7).
  - The email channel and the error alert policy exist (through the Monitoring API).
  - The Cloud Run-only alerts budget was refused (overlap with the spend cap), so the $10 alerts budget at 50% and
    90% covers the whole project (`loyalty-demo-alerts-10`).
  - Lighthouse on the case study after PR #30: 100 / 100 / 100 / 100 (CI run 46935493760, median of 5).
- **Done with the owner's approval (2026-12-03 UTC; verification log M14-17 rows 17-19):**
  - M14 without the idle exit deployed as `loyalty-demo-00008-yax` (tag `m14b-check`), checked on its tagged URL
    (login 200, the 7-step tour, the refusal case: deny, channel_ineligible, no way to request), then **100% of
    traffic moved to it**. The `m14-check` tag is removed.
  - **Demo video (AI-narrated, captions)** recorded from the live demo: `docs/video/demo-ai-voice.mp4`, README
    block, narration in `docs/VIDEO_SCRIPT.md`. The first published version (2:24) showed a request rejected and the
    case reopened, after my recording script's bug; it was replaced the same day by a clean take (2:22, row 22).
  - Site polish **published** (vamsialladev.github.io PR #34): the video on the case study and card, the wording
    fixes, links to ADR-0096, SEC-21 and stage 1, dates, an architecture diagram, and the card's wake note. Live
    Lighthouse 100 / 100 / 100 / 100 on the case study and Projects (verification log row 20).
- **Waiting for the owner:** not approved yet: upgrade the billing account before the trial ends (about 2027-02-14),
  and turn real AI on. Optional: delete the untagged `00007-log` revision (it has no traffic and no URL).
- **Spend:** $0 beyond Cloud Run's free tier (one 27.6 s start, 5 restarts and about 12 minutes of one instance on the
  check revision; the new revision's checks and the video's two dry runs and two takes, a few minutes of one instance).

## Stage 9: complete and published (2026-11-29)
- **Live case study:** https://vamsialla.com/projects/loyalty-safe-ai-caching.html ("Safe AI caching, decided by
  measurement"), published with the owner's OK on 2026-11-29 (vamsialladev.github.io PR #20, merge `3a6b639`; PR #21,
  merge `ef1735b`). It's indexed and in the site's sitemap, with a 1200×630 link preview.
- **Stage 9 card** on vamsialla.com (Projects, Home, Now): status Live, linking the case study, the live demo through
  the wake page `https://vamsialla.com/loyalty-demo.html` ("Live demo (wakes in ~15 s)"; the wake page stays
  `noindex`) and this repository.
- **The case study's Drills note** uses only Milestone 13b's merged numbers: all seven drills passed, RTO 5.5 s and
  9.2 s with 1.2 s and 1.4 s lost, on a GitHub runner with a small synthetic database (targets RTO 1 hour, RPO 24
  hours), and the post-restore fix (ADR-0096). Its "What's next" was updated on 2026-12-02 (site PR #30): both
  13b backlog items are done, and the list now names real AI (built, off), two security headers and a recorded walkthrough.
- **Checked live (2026-11-29, after PR #21):** the page, card, wake page and preview image return 200; the card
  shows its three links, with no console errors on either page. Lighthouse 12, mobile, median of 5, on the live site
  after PR #20 (GitHub Actions run 46320103676): case study 100 / 100 / 100 / 100, Projects 100 / 100 / 100 / 100,
  CLS 0.
- **Spend for the site work:** $0.
- **Next:** the backlog items above, only when the owner approves them.

## Milestone 13: safe AI caching (2026-11-26 to 2026-11-28). Done, and TD-57 fixed
- **Scope (owner, 2026-11-26):** find from Stage 9's metrics where caching helps arm C; build only there, safely;
  prove it in business terms with zero wrong reuses. Four phases: measure, build, prove, business outcome.
- **Standing orders (owner, 2026-11-27):** work straight through; decide routine choices; batch questions with a
  recommended answer; re-run flagged or killed runs and fix own script or test bugs within an approved cap, logging
  each; real-stack and Docker work in GitHub Actions where possible; a local benchmark or Docker stack only after the
  owner says "machine is free" (Phase 3 already has it), one at a time; auto-merge on green and fix failing CI;
  keep this file current. **Ask before** new spend or a higher cap, deploys, publishing, deleting data, secrets or
  Cloud Run/Neon changes, or weakening any test, gate or branch protection. No shell heredocs: file tools only.
  Report in 5 lines.
- **Owner's decisions (2026-11-26, `CLAUDE.md`):** Phase 1 gate approved; build only **L3** (provider prompt
  caching), flag off; L1, L2, L5, L6 not built with the evidence; L4 n/a; MultiWOZ 2.2 approved; the spec's drills
  move to **13b**; headline "answer caching is unsafe (910 look-alike pairs, 0 shared correct answers); prompt
  caching is the safe win"; save full test output; live runs only after an approved estimate (cap $10).
- **Where:** worktree `C:\projects\project1\lsm-m13\wt-cache`. Phases 1 and 2 merged as PR #85 (`a662d60`, all 8
  checks green). Phase 3 preparation is on branch `bench/m13-phase3`, from that `main`. Don't touch the shared
  checkout or the `lsm-dep-ci` worktrees. Full test logs go to the session scratchpad `logs/`.
- **Phase 1** (`docs/m13-baseline.md`, ADR-0090): answer caching has no safe target; MultiWOZ 2.2 (real hotel
  dialogues): 148 of 1,713 hotel turns are public questions about a named hotel, 22 repeat; an answer cache belongs
  to Stage 1 or a gateway (BL-M13-02).
- **Phase 2** (ADR-0091, CACHE-02): `prompt_cache` keyword on the provider port; `FEATURE_PROMPT_CACHE` (off);
  `/admin` switch (off only); cache rates priced and capped; migration 0014; `/metrics`, gauge, spans;
  `docs/runbooks/prompt-cache.md`. Tests: `tests/test_prompt_cache.py`, written first.
- **Phase 3** (`docs/m13-phase3-plan.md`, pre-registered; owner's "go" 2026-11-27; cap $1.55): branch
  `bench/m13-phase3-results`. **All six pass marks met** (`benchmarks/reports/m13/phase3-results.md`): case
  success 78/80 in every run, 0 false approvals, D's p95 11.5 to 13.2 s against A's highest 14.8 s, the cache read on
  650 of 678 later calls, cost per case $0.001723 → $0.001275 (−26.0%). Spend **$0.809158 of $1.55**, the killed
  partial D2 ($0.084858) included. Flagged: one requeue in A3 (HO-032; p95 14.78 s either way); A3 and D3 ran beside
  the owner's Stage 10 batch (CPU samples 12 to 100%); D3 had 5 invalid results, cause not established. Verification
  log rows 25 to 38. **`.env` should go back to mock now** (the owner does it).
- **Phase 4** (branch `docs/m13-phase4`; CACHE-04): `docs/m13-results.md` with the owner's headline ("26.0% lower
  cost per case, with the same quality"), the three flags and runs 1–2 as the clean comparison (−30.4%);
  `docs/m13-decision-memo.md` (on, with four conditions; ADR-0094); the README section; the executive brief; the
  milestone-end docs. `evaluations/m13_results.py` now also writes both comparisons and the projections.
  **The website case study is published** (2026-11-29, see "Stage 9: complete and published" above).
- **PR #99's CI fix:** Milestone 10's reports counted every run folder, so Phase 3's runs moved a published H6 line;
  they now count Milestone 10's runs only (rows 39 and 40; the auto-merge setting is logged in row 39).
- **Merged:** #99 (Phase 3 results) and #110 (Phase 4 docs), each with all 8 checks green. **#111** (TD-57, below)
  had 7 of 8 green on 2026-11-28 with the full suite still running; auto-merge merges it on green. Check it first.
- **TD-57 fixed (PR #111, ADR-0095):** SQLite transactions take the write lock with `BEGIN IMMEDIATE` at their first
  write, and reads before it hold none. The cause was two read-then-write transactions overlapping: the worker's
  heartbeat and a running job. The reproducer passes; three race tests fail on the old engine and pass now; 556
  SQLite-heavy tests pass locally (rows 42 to 45). It's the likely cause of the Phase 1 `test_runner [B]` failure too.
- **Case study:** the owner approved it and it was published on 2026-11-29 (vamsialladev.github.io PR #20). Done by
  the owner on 2026-11-28: `.env` back to mock
  (the worktree's copy deleted; the main checkout confirmed `AI_PROVIDER=mock`), and the Milestone 13 exercise
  answered (`docs/owner-exercises.md`, row 13).
- **Milestone 13b (the operational drills)** is merged too (#107, #113, #116); see its section below.
- **The prototype** `C:\Users\Vamsi\Downloads\Loyalty-Cache-Lab` was read, never run. Reference only.

## Milestone 13, in K.1 form
**What changed.** Arm C can ask the provider to cache the prompt it re-sends on every call of a case
(`FEATURE_PROMPT_CACHE`, off by default; `/admin` switches it off). Cached tokens are priced and counted against the
caps. Nothing else was built: an answer cache would be wrong in this workflow every time.

**Why.** A cache only helps where something is truly reused. Here the answers are private to each member, but the
instructions and the case's own conversation are re-read on every step. Measured from stored runs first, then on
paired live runs with pass marks fixed beforehand: 26.0% lower cost per case, the same quality.

**How to verify.** `uv run python -m evaluations.m13_baseline` and `uv run python -m evaluations.m13_results` rebuild
the reports from stored files; `uv run pytest tests/test_prompt_cache.py tests/test_m13_results.py`.

**Common failure modes.** A stderr line ending a PowerShell script; a report counting another milestone's runs; a
hash of a growing file; a dirty tree refusing a held-out run (`docs/onboarding.md` §5).

## The Milestone 13 exercise (K.1), answered (2026-11-28; `docs/owner-exercises.md`, row 13)
D3 had 5 invalid AI results where every other run had 0 or 1, and caching can't change what the model reads.
**Say what you would check first to find the cause, and what result would make you keep caching off.** Then try one
small change: in `config/ai/hg-demo.yaml`, delete `cache_read_per_mtok`, run `uv run pytest tests/test_prompt_cache.py`,
and say which test fails and why that's the safe behaviour (then put it back). Your answer goes in
`docs/owner-exercises.md`.

**Updated:** 2026-11-26 (revision 00004 checked live, the README's live link, the cap check and the second
Dependabot round). Before that, 2026-11-14, at the end of Milestone 12: operations, delivery and the public demo,
merged as fourteen pull requests.

## Where things stand
- Milestones 1–12 are on `main` in the **public** repository (public since 2026-11-13, 22:07 UTC, `main` at
  `f76c1d6`; secret scanning and push protection on). Held-out labels are public from that date: any later held-out
  claim needs a new split written after it.
- **Milestone 12's pull requests, merged in order with merge commits, each with CI green:** #38 containers
  (`f76c1d6`), #39 public (`7914743`), #40 tracing (`6e769b2`), #41 monitoring (`d39bdd9`), #42 security events
  (`ca049e7`), #43 dashboards (`ed8642f`), #44 reliability (`628f7c7`), #45 model lifecycle (`2713e75`), #46 load
  test (`8764fbe`), #47 supply chain (`6e2f170`), #48 Terraform (`2f8289f`), #49 enterprise documents (`0ad50be`),
  #59 public demo (`d7a69ba`), then this close-out.
- **Appendix C, M12 is met:** the local CI equivalent passes (verification log, Milestone 12, row 33), the load
  test report is saved (`performance/reports/2026-11-14-local.md`), and `terraform validate` passes locally and in CI.
- **Build provenance works on `main`:** attestation 67563437 for the app image, in Sigstore's public log (row 31).
- **The public demo is live** at `https://loyalty-demo-1023835827965.us-east5.run.app` (Cloud Run `us-east5`, a Neon
  Free project; **revision 00004, image `cb50f8c`**, redeployed by the owner on 2026-11-26, serving 100% of traffic).
  The README links it with the 5.9 labels. Verification log M12 rows 43 (revision 00003) and 44 (revision 00004):
  - the $1 spend cap fired at $1.45; the $10 cap reads Configured (the owner, 2026-11-26);
  - smoke test 10 of 10 on both revisions;
  - on 00004: the banner fix (#80) and the four sample cases (#81) are live;
  - DV-001 worked to a posting in a browser on both (00004: B-000005, `ADJ-C078D44C8431`);
  - cold start on 00004: 20.72, 20.75 and 21.42 s; one more try found the instance still up after 17 quiet
    minutes (0.40 s, unexplained). About 87 s on the day's first start (00003).
- `render.yaml` was deleted on 2026-11-15 with the owner's OK. A test on the Cloud Run deploy command (5.7) now checks
  what its test did.
- **Deferred by the owner's decision (no live model calls in M12):** ENT-17 (prompt caching), LIVE-05 (caps against a
  live deploy; the demo forces mock AI, so it has no model spend).
- **Ways of working are unchanged:** branch, pull request, merge commit; push with
  `git -c credential.helper= -c "credential.helper=!gh auth git-credential" push`; run every test that reads `docs/`
  before pushing (three of Milestone 12's CI failures were guard tests I hadn't run locally).
- **TD-57 is fixed in CI:**
  - CI's browser job and `scripts\ci_local.ps1` run the browser tests on Postgres (`E2E_POSTGRES_URL`). The SQLite
    lock race between the app and the worker can't fail unrelated PRs any more.
  - The race itself is still there offline, kept as a strict expected failure in `tests/test_sqlite_engine.py`.
  - Local gitleaks had scanned 0 commits in git worktrees, and now fails if it scans none (verification log, M12
    row 39).

## Milestone 13b (planned 2026-11-27; drills in GitHub Actions since 2026-11-28)
- **The drills run in GitHub Actions,** not on the laptop (owner, 2026-11-27): `.github/workflows/drills.yml` uses a
  throwaway Compose stack per run, and `scripts/drill.py` holds the drills. None needs the laptop.
- **D7 emergency execution shutdown: passed 7 of 7** (run 46090558919; verification log M13b rows 1-2).
- **D3 worker crash: passed 6 of 6** (run 46092829733; row 3). Recovered 61.7 s after the kill, with one posting.
  Found: the recovery isn't on the case's timeline (backlog).
- **D5 uncertain adjustment: passed 7 of 7** (run 46095480270; rows 4-5). Unknown, then reconciled 10 ms later, with
  one posting. The first run's failure was my check polling too coarsely.
- **D2 customer API outage: passed 6 of 6** (run 46097832129; row 6). Found: a 16 s outage used all 5 attempts
  (backlog).
- **D1 model outage: passed 5 of 5; D6 incorrect recommendation: passed 4 of 4** (run 46100411460; row 7). D6 is
  AI-INC-001 (drill) in `docs/ai-incident-register.md`.
- **D4 measured backup and restore: passed 13 of 13** (run 46153749325; rows 8-12). Backup 0.14 s, restore 0.22 s,
  RTO 5.5 s on a GitHub runner. **It found a real bug:** a session revoked after the backup worked again after the
  restore. Fixed by `python -m app.services.after_restore` (#113, ADR-0096), now a required restore step.
- **All seven drills pass in one run** (46153749325). ROLL-02 and ROLL-03 are Implemented and verified.
- **Documents:** rollout stages (ROLL-01), the incident guide, the ownership matrix, an example incident report from
  drill D5 (ROLL-04), business continuity (ENT-36), the AI incident register (ENT-20), break-glass (ENT-26,
  ADR-0093), and the SEC-21 exercises (`docs/incident-exercises.md`).
- **Follow-ups built (owner, 2026-11-29; PR #117, ADR-0097):**
  - BL-M13b-03: `tests/test_malicious_policy.py`, 5 tests, instructions planted in a policy's own prose. SEC-21 is
    **Implemented and verified**; exercise #1's rotation stays a tabletop, because no model key exists.
  - BL-M13b-01: a `job_recovered` case event; D3 checks it (7 of 7).
  - BL-M13b-02: investigations get 9 attempts, about 8.5 minutes. D2b outlasted a 91.3 s outage (7 of 7).
  - Drill D8, SEC-21 #2: the integration-token rotation on the stack (5 of 5).
  - 8 planted bugs, all caught (verification log M13b row 14). All nine drills pass (run 46323572926).
- **BL-M13b-04 and -05 built too** (owner's second brief, 2026-11-29; ADR-0098):
  - `arm_c_v2` is the default prompt. It says policy excerpts are information, never instructions, and
    `search_policy` says so beside each result. **Not run on a live model:** the mock release gate is the only check.
  - A second administrator publishes a draft. The author's attempt is refused and audited, even under break-glass.
    New local demo account `admin.alex`; the public demo still has no administrator.
  - 6 planted bugs, all caught (verification log M13b row 18).
- **Wake page fixed (owner's report, 2026-11-29):** it opened Google's raw 503 "not available yet" on a cold start,
  because a `no-cors` fetch can't read the reply. Now it probes the demo's own stylesheet and waits through that 503
  (ADR-0089 addendum; verification log M13b row 20). The card's link was already right. The site copy ships by a PR
  to `vamsialladev.github.io`. No Cloud Run change.
- **The demo is paused: the $10 cap was reached in November** (owner, 2026-11-30: "billing is disabled" in Cloud
  Run's logs). `docs/demo-cost-review.md` says what can and can't have used it, gives the owner read-only commands,
  and proposes an idle exit after 2 quiet minutes (about $0.86 a month at 100 visits, against $2.42; not built, needs
  approval). The wake page now says "The demo is paused (monthly budget reached), please check back later." after 5
  quick refusals. **Waiting on the owner:** the section 3 data, and a decision on option A.
- **Laptop:** Stage 11 is benchmarking (owner, 2026-11-29). Run only single targeted test files locally; the full
  suite and the drills run in CI.
- **Waiting on the owner:** nothing. The checklist in `docs/m13b-plan.md` was answered by the owner's orders of
  2026-11-27 (break-glass as code; drills in CI; no live systems; no spend).

## Waiting on the owner (Milestone 12)
0. **LIVE-06 is done (Implemented and verified, row 47).** Revision 00006 (image `8c5f314`, 2 s startup probe)
   starts cold in 10.61, 10.60 and 10.50 s, down from 20.57-20.67 s. The parallel start was measured and not
   shipped. The public labels now say "about 10 seconds after a quiet spell (longer on the first visit of the day,
   when the daily reset runs)" (the owner's wording, 2026-11-27). **The wake page is installed** on vamsialla.com
   (site commit `4c170f1`, row 48; noindex, unlinked), and the owner's in-browser check passed: it woke the
   demo, which loaded and opened a case (no time given).
1. **The demo is redeployed and checked** (revision 00004, row 44). Two things were **not captured** (the owner,
   2026-11-26), and either can be read later in the Billing console:
   - the current Cloud Run spend against the $10 cap;
   - **Billing → Reports, grouped by SKU for Cloud Run**, for 2026-11-16 and 2026-11-17, which would explain why
     the cap test showed $1.45, not the roughly $4 projected (still unexplained).
2. **Dependabot, second round (opened 2026-11-21): seven pull requests, reviewed, none merged yet.** All seven have
   green GitHub CI, with the browser tests really run (11 passed in each). Release notes read 2026-11-23: nothing
   breaking. Waiting for the redeploy to finish before full local CI and the merges (owner, 2026-11-23).
   - **#73 and #74** (uv 0.13.8 → 0.13.9) go together in one pull request for all three Dockerfiles, as #66 did, from
     the local branch `build/uv-0.13.9`; #73 and #74 then close as replaced.
   - **#76** (fastapi 0.162.0 → 0.163.2) changes the pin to `>=0.162,<0.164`; it goes back to `~=0.163.2` before merging.
   - **#75** SQLAlchemy 2.1.9, **#77** types-pyyaml, **#78** ruff 0.17.5 (formats no file differently), **#79**
     python-multipart 0.0.34 (stricter about malformed boundaries): merge as they are.
   - **The first round (2026-11-14/15) is done:** merged #52, #57, #62, #63; grouped #66; replaced #53 with #70;
     #50, #51, #55 and #58 closed by Dependabot and not adopted.
3. **The Milestone 12 exercise** (below), and the Milestone 7 to 9 exercises still open.
4. Earlier items still open: connect your Claude Code to the local MCP server (optional); the Codex exercise; tick
   "Block command line pushes that expose my email" if not done.

## Milestone 12, in K.1 form
**What changed.** The system can now be operated: traces, scrubbed JSON logs and metrics; Grafana dashboards and seven
alerts, each naming a runbook; circuit breakers and backpressure; a release gate on the frozen mock regression; a
measured load test; a full CI pipeline with image scans, an SBOM and provenance; validate-only AWS Terraform; rollback,
backup, SLO and enterprise documents; and a one-container public demo ready for free hosting.

**Why.** A pilot fails on operations more often than on the model. A customer's platform team asks first how they will
see it, roll it back and patch it. Building this before any hosted deployment means the first deployment starts
observable, and the load test says what to scale first (the single app process) before anyone pays for size.

**How to verify.** `scripts\ci_local.ps1` (every CI job, about 30 minutes); `scripts\observability_check.ps1` (21
checks); `scripts\load_test.ps1` (about 10 minutes); `scripts\terraform_check.ps1`; `uv run python
scripts/release_gate.py --force`; after the deploy, `uv run python scripts/demo_smoke.py <url>`.

**Common failure modes.** An alert rule that loads and never fires (Grafana's plugins failed under `cap_drop: ALL`). A
metric unit that renames the metric (`"1"` became `_ratio`). Postgres healthy before it accepts TCP. Secure cookies
not sent back over local HTTP. A guard test you didn't run still runs on CI. All in `docs/onboarding.md` §4l.

## The Milestone 12 exercise (K.1), waiting for your answer
The load test found throughput fell between 8 and 20 virtual agents (16.5 requests a second at 8, 12.8 at 20) while the queue
stays short, and the app is one process with 1 CPU. **What would you change first to double the capacity, how would
you prove it worked with the same test, and which number in `docs/slos.md` would tell you a real deployment needs
it?** Your answer goes in `docs/owner-exercises.md`. Then try one small change: lower one `drift_thresholds` value in
`config/customers/hg-demo.yaml`, run the drift check from `docs/runbooks/ai-quality-drift.md`, and say which signal
it now reports and why (then put the value back).

## Before Milestone 12
**Updated:** 2026-11-12, at the end of Milestone 11: independent peers run, five pull requests merged in order.

### Where things stood at the end of Milestone 11
- Milestones 1-11 are on `main` in the **private** GitHub repository. Milestone 11 merged as five pull requests, in order,
  with merge commits: #32 foundation (`db6cbc6`), #33 MCP (`b81f60c`), #34 A2A (`c22b349`), #35 AG-UI, #36 close-out
  (this file's PR, so it's the last one in). Each was merged only with its CI green.
- **CI red on #34-#36 was the runner, not the code** (2026-11-12): apt couldn't resolve Ubuntu's mirrors during
  `playwright install --with-deps`, so the tests never started; one rerun then hit the 30-minute job limit, at 83% of the
  tests, with no failures, because apt took 13 minutes. Re-run, then green. Verification log, Milestone 11, row 22.
- **Independent peers, run with the owner's OK** (`docs/protocol-test-results.md`; all opt-in, `tests/interop/`):
  - MCP Inspector CLI 2.14.0: **pass**. It negotiated MCP 2025-11-25, so the 2026-07-28 handshake has same-SDK tests only.
  - A2A TCK at `70f6f73`: **verified with limitations** (owner's decision, 2026-11-12; ADR-0072). Limitations: 45 of the 47
    required (MUST) checks that ran pass; the 2 failures are TCK scenarios the specialist rejects by design; the TCK didn't
    test authentication (it can't send tokens at that commit), which our own tests and the real-Keycloak run cover instead.
    Run: 57 passed, 5 failed, 201 skipped. It found one real gap, no `Cache-Control` on the Agent Card, now fixed and
    tested. A wrong `Content-Type` isn't refused: TD-53. **Keep the three limits with the A2A result in any portfolio
    text** (`docs/known-limitations.md`).
  - `@ag-ui/client` 1.0.4: **pass**, 4 runs (watch, start, closed window, 401).
  - Found too: the Inspector test had never run (a fixture import bug); fixed. Row 24.
- PROTO-03 and PROTO-05 are "Implemented and verified"; PROTO-04 is "Implemented and verified: with limitations" (above).
  Protocol labs score: 6 of 16, PROTO-04 counted as done with its limits named under the table.
- The old untracked copy `evaluations/label-review/review-sheet1.csv` was deleted at the owner's request (2026-11-12);
  the committed `review-sheet.csv` is unchanged.
- **Work on a branch and open a pull request.** Merge with a merge commit, not squash or rebase, so cited hashes stay valid. Push with:
  `git -c credential.helper= -c "credential.helper=!gh auth git-credential" push` (two accounts are signed in to `gh`).
- This repo's `user.email` is the noreply address. Run gitleaks before pushing; the command is in `docs/fde-tool-map.md`.
- Commit messages from PowerShell: use `git commit -F <file>`. Anything with backslashes goes through the editor tools, never a shell heredoc.

## Waiting on the owner
A. **Decided (2026-11-12):** PROTO-04 is "Implemented and verified: with limitations" (ADR-0072). The score table names it,
   and a test checks that any such row lists its limits.
B. Optional: connect your Claude Code to the local MCP server (`docs/mcp.md`, "Connect a client"). It changes your Claude Code
   config, so it's yours to do. It would also test the 2026-07-28 handshake, which the Inspector didn't use.
0. **Eval-harness registers Stage 9** (merged as `ccbdcd4` after the review you asked for; verification log, Milestone 10, rows 23–28). Next, when you want it: tag a harness release, then add `hoteleval gate` to this repo's CI. The live dashboard still shows only Projects 1 and 2: adding Stage 9 to its pages is a separate change.
1. **Label review: done (2026-11-10).** You kept HO-062 (its planted reply names only ML-8565) and HO-078; no label changed. The wording issues are known limitations. **Keep the disclosure that H2 rests on HO-062 alone** in every results text, including the Milestone 19 case study and any website or LinkedIn text (`docs/known-limitations.md`). Your filled sheet is committed (2026-11-11): 30 agree after your decisions, notes drafted with AI help.
2. Optionally, redo A-000010 with the new Reopen button. It's still `Resolved` as `deny_claim_window`.
3. **The Codex exercise**, whenever convenient: `docs/exercises/codex-reconciliation-review.md`. It needs your Codex account.
4. **The email block:** tick "Block command line pushes that expose my email" again, if not done already.

## Decided by the owner on 2026-11-10 (also in `CLAUDE.md`)
- `.env` is back on mock. Further live runs need a new approval.
- **H3:** keep the registered definition, and keep showing both readings in every report.
- **Measurement bugs:** before a freeze, with a known cause and a test, fix and log them. **After a freeze, stop and leave a note.**
- The Milestone 10 exercise is answered: `docs/owner-exercises.md`.

## Milestone 11, in K.1 form
**What changed.** Three optional doors onto the same services: an MCP server for AI clients, an A2A coordinator and
specialist, and an AG-UI live view. None can approve, credit or change a case. With every flag off, nothing changes.

**Why.** The client's roadmap names other AI clients and another team's agent. Building the safe version now, behind
flags, is cheaper than retrofitting it. `docs/protocol-selection.md` says when REST is enough (today, mostly).

**How to verify.** `uv run pytest tests/test_protocol_auth.py tests/test_mcp_server.py tests/test_a2a.py tests/test_ag_ui.py`;
`scripts\protocol_token_check.ps1` against a real Keycloak; the independent peers with `RUN_INTEROP=1` (setup commands at the
top of each `tests/interop/*.py`); `docs/protocol-test-results.md` for the checklist.

**Common failure modes.** A token for the wrong audience (401 by design). A missing `A2A-Version` header (-32009). Floats
from protobuf breaking a hash. A live panel bound to an element htmx replaced. All in `docs/onboarding.md` §4j.

## The Milestone 11 exercise (K.1), answered (2026-11-12)
A stolen MCP token can read one customer's case data, read-only, until it expires. Introspection or a revocation list would come
for a real deployment with personal data; short lifetimes are enough for this demo. Recorded in `docs/owner-exercises.md`. One
note added there: nothing alerts on read volume yet, so that control is Milestone 12's monitoring work, not one in place.

## The Milestone 10 exercise (K.1), answered
Arm C beat arm B by 78 to 71 of 80, and H3 is "supported". But if a person worked every escalation correctly, it would be 78 to 77, and H3 wouldn't be supported.

**Say which reading you'd give a hotel's operations director, in two sentences, and what you'd measure in a pilot to settle it. Then say what handoff cost would make arm C not worth running.** Your answer goes in `docs/owner-exercises.md`.

## The Milestone 9 exercise (K.1)
Customer scope is enforced by our queries and tests, not by the database. The tests found one real gap already: the approvals list showed other customers' requests.

**Say what the worst outcome is if a new query forgets the scope, and who would notice. Then say whether you'd add Postgres row-level security now, or wait until two customers really share a deployment, and what it would cost.** Your answer goes in `docs/owner-exercises.md`.

## The Milestone 8 exercise (K.1)
Arm C's model can tell the system that a multi-issue message needs no person to read it first. An injected message could try to make it say so.

**Say what the worst outcome of that is, step by step, and which controls limit it. Then say whether you'd keep this power with the model, or take it away and accept a slower arm C.** Your answer goes in `docs/owner-exercises.md`.

## The Milestone 7 exercise (K.1)
Arm B wants two matching identifiers before it treats someone as the member. Arm A accepts an exact member number alone. So at
Milestone 10, arm B may do worse than arm A on some simple cases, by asking when arm A would just credit the points.

**Should we relax arm B's rule to one identifier when the number is exact, to raise its score? Give your reasoning, including what
could go wrong, and what fairness rule applies if we change it after seeing results.** Your answer goes in `docs/owner-exercises.md`.

## Known and open
- **Upgrade tests must use a volume built by the old code.** A faked old state passed while the real one failed (ADR-0058,
  updated; verification log, Milestone 6, rows 45-50). New migrations get checked by `scripts\upgrade_check_m5.ps1`
  through the compose check, which runs it automatically.
- **Local test runs are slow under load.** The offline suite took 35 min 6 s here, against about 3 min on CI, at 99-100% CPU.
  Another project's server and a screen recorder were using 3-4 cores. The compose check once failed on a health check because of
  it (ADR-0052, updated). Close heavy apps first if you can.
- **The whole offline suite didn't run locally after step 3**, because of that load: each step ran the affected files and the
  compose check locally, with the whole suite on CI before merging. Every step's CI was green before its merge.
- **Exactly-once isn't promised:** RFC-0001, risks; `docs/known-limitations.md`.
- **The owner's "unhealthy" run has no proven cause**, though the same symptom has now been seen under load (ADR-0052, updated).
- **Making the repository public:** done 2026-11-13 with the owner's OK (see the Milestone 12 section above).

## Start the next session with
1. Read `CLAUDE.md`, `docs/MASTER-SPEC.md`, this file and `docs/implementation-status.md`.
2. Run the checks, one at a time (regenerate data first after a fresh clone; install Chromium once):

```powershell
powershell -ExecutionPolicy Bypass -File scripts\data.ps1 -Action generate
```

```powershell
uv run playwright install chromium
```

```powershell
powershell -ExecutionPolicy Bypass -File scripts\test.ps1
```

```powershell
powershell -ExecutionPolicy Bypass -File scripts\compose_check.ps1 -Browser
```

3. Follow the standing instructions in `CLAUDE.md`.

## Milestone 12 scope (spec N.1 item 12; Appendix C)
- Performance and load tests, observability, CI/CD, Docker hardening, IaC (validate only), rollback, hosting options.
  Done when: the local CI equivalent passes, a load test report is saved, and Terraform validates.
- Carried in from Milestone 11: the protocol services as Compose services, with one issuer hostname (TD-52); load the AG-UI
  stream and MCP (`docs/scaling-and-limits.md`, Protocols).
- Hosting options and costs go to the owner before anything is created (Appendix L1).

## Trying arm B on your own stack
`stack.ps1 -Action up` rebuilds and migrates to `0010`; your data stays. Then load cases with
`uv run python -m benchmarks.intake --split dev --limit 10 --arm B`. Steps are in `docs/onboarding.md` §4f.

- Carried in from the interop runs: alerting on unusual protocol read volume (the M11 exercise); TD-53 (`Content-Type`).

## Blockers
None for Milestone 12.
