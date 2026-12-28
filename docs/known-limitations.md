# Known limitations

Kept current at every milestone. Each line says what is limited, why, and what would change it.

## Added in Milestones 14-17 (2026-12-01 onward)
- **Real AI's per-visitor limit is per demo session** (AI-18, `docs/demo-real-ai.md`). Visitors share the demo
  accounts, so signing in again starts a new session and a new allowance. The shared $0.50 daily cap bounds the
  money. A per-address limit would need Cloud Run's forwarded address from a trusted header.
- **The idle exit (LIVE-08) and the fast reset's live timing (LIVE-07) aren't proven on Cloud Run** until the owner
  deploys them to a no-traffic revision (`docs/demo-cost-review.md` section 7).
- **The kill switch and break-glass have no showcase case** in the public demo, which has no administrator (SEC-18,
  ADR-0093). The guided tour explains them instead.
- **ZAP's baseline is passive and unauthenticated:** it scans the sign-in page and what the spider reaches, not the
  signed-in console. Its six warnings are in `docs/load-test-results.md`.

## Added in Milestone 12 (2026-11-13 onward)
- **The held-out labels are public** since the repository was made public on 2026-11-13 (`main` at `f76c1d6`;
  `docs/public-readiness.md`). The Milestone 10 results were run and frozen before, so they stand. **Any future
  held-out claim needs a new split written after 2026-11-13.**
- ~~CI runs only on pull requests into `main` and pushes to `main` (ADR-0076).~~ Lifted the same day: the repository
  is public, so CI is back to its normal triggers.
- **Keycloak is defined twice** (`docker-compose.yml` profiles and `docker-compose.oidc.yml` for
  `scripts\oidc_check.ps1`), so a change to one must be copied to the other (ADR-0074).
- **Telemetry scrubbing is pattern matching** (ADR-0077): the same limits as `app/ai/redaction.py` (a phone number
  written in words, or a street address, passes). Query strings are removed whole, so a lookup's filter values never
  appear in a trace, even when debugging would want them.
- **The GenAI attribute names may change:** the conventions are in Development, with no release (ADR-0077). Model
  spans have run only against the mock provider in Milestone 12 (no live calls).
- **The mock API's database queries aren't traced**, only its requests: it stands for the customer's system and
  shares no code with the app (TD-55). Database spans in the app come from engine events, not the official
  instrumentation (TD-54).
- **Monitoring numbers are computed on request** from the stored tables (ADR-0078): every `/metrics` view and drift
  report reads all cases. Fine at synthetic volumes; the load test (PR 4) measures it.
- **Drift thresholds, the 10% QA rate and the QA rubric are assumptions**, not measurements; the rubric is proposed
  until user acceptance testing (Milestone 18). The category mix uses the queue, the only request category the app
  has. Provider spend is one total per deployment, like the spending caps.
- **The public demo runs on Cloud Run + Neon** (ADR-0088; live since 2026-11-22, verification log M12 row 43). A visitor after a quiet spell waits about 21 s for the first page, and about 87 s on the day's first visit, which also runs the reset. The Playwright suite can't run against it (it needs the database), so the hosted checks are the smoke test and a browser walk-through. The demo
  runs three processes in one container (TD-56). The daily reset runs at the first start after 24 hours, or in place
  if the instance has been awake that long. On Cloud Run the costs are projections until measured, and the $10 spend
  cap pauses the demo until the next month if it's reached.
- **The AWS Terraform has never met AWS** (ADR-0085): `validate` checks types and references, not behaviour. One NAT
  gateway (a cost choice) is a single point of failure for outbound calls. The restore steps are untimed until the
  Milestone 13 drill. The SLOs are proposals: no availability has been measured anywhere.
- **Supply chain** (ADR-0084): Trivy's image scan checks vulnerabilities, not secrets (its secret rules flag
  docstrings in a dependency); provenance is attested only for builds on main, and on a saved image file, because
  there's no registry; images take Debian's updates at build time, so two builds of one commit can differ (the SBOM
  says what each holds). The deploy workflow has never run: there's no AWS account.
- **The load test is one laptop, mock dependencies, one app and one worker process** (ADR-0083): not production
  capacity. Protocol traffic, AG-UI streams and the model provider weren't loaded; CPU wasn't sampled during the run,
  so "the app process is the first limit" is an inference. Virtual users share four demo accounts, so the per-user
  rate limit was lifted for the run.
- **Shadow and the release gate run on the mock only** (ADR-0082): the mock decides by rules, so a candidate prompt
  can't show a quality difference there. Live shadow, canary routing and prompt caching (ENT-17) need an approved
  budget. Retirement dates are entered by hand from the provider's pages; none is published for the current model.
- **Circuit breakers are per process** (ADR-0081): with several workers, each learns of an outage on its own. The
  thresholds (5 failures in 30 s, 30 s cooldown) and the backpressure limit (200 waiting investigations) are
  assumptions until the load test measures the clearing rate.
- **Traces leave the process only with `OTEL_EXPORTER_OTLP_ENDPOINT` set.** The default stack exports nothing; the
  local collector and dashboards come with the `observability` profile (ADR-0080).
- **The observability profile is for one machine:** Grafana keeps the image's built-in admin/admin (localhost only,
  anonymous viewers read-only); alerts show in Grafana with no contact point; logs stay in `docker compose logs`, not
  Loki; Prometheus keeps 7 days. Its Grafana needs two Linux capabilities back (`DAC_OVERRIDE`, `FOWNER`) to install
  its bundled datasource plugins at start. Alert thresholds are assumptions, and owners are proposed roles.

## Added in Milestone 11 (2026-11-12)
- **A2A (PROTO-04) is verified with limitations** (ADR-0072). (1) 45 of the 47 required (MUST) A2A TCK checks that ran
  pass. (2) The 2 failures (DM-ART-001, DM-MSG-001) are TCK scenarios the specialist rejects by design: it accepts only
  an evidence request. (3) The TCK didn't test authentication, because it can't send tokens at commit `70f6f73`; that is
  covered by `tests/test_a2a.py` and the real-Keycloak run instead. **Keep all three limits with the A2A result in every
  text that states it, including the Milestone 19 case study and any website or LinkedIn text.** Would change with a TCK
  release that sends tokens and a test agent for its scenarios.
- **MCP's 2026-07-28 handshake has same-SDK tests only.** The MCP Inspector CLI 2.14.0 passed but negotiated
  2025-11-25. Would change when an independent client that speaks 2026-07-28 (Claude Code, for one) is connected.
- **Nothing alerts on unusual protocol read volume yet.** Calls are rate-limited and audited, but no alert reads the
  audit (the owner's Milestone 11 exercise). Milestone 12's monitoring work.

## Added after Milestone 5 (2026-11-03 to 2026-11-04)
- **A note's length is not its quality** (ADR-0054). `deny_other` with 20 characters can still close a case wrongly, and
  a rule-based code against complete evidence is still an override with any non-empty note. Both are logged as overrides
  for review. Evidence-free rule-based closes are now refused (TD-17, closed).
- **Exactly-once isn't promised.** A posting can land between the re-check and the submit, a platform's lag can outlast the
  settle window, and a platform can forget keys (RFC-0001, risks). These are stated, and a pilot must measure them.
- **The settle window (60 s) and approval expiry (24 h) are assumptions** (TD-21).
- **Changed evidence is noticed at approve and execute, not when it changes** (TD-18). Nothing stale executes.
- **Search needs every word to match, in English** (`docs/retrieval.md`). Rule values come from front matter, so search can't
  change what a stay is owed.
- **The kill switch can't recall a submission already on its way:** at most one per worker (ADR-0061).
- **Arm B and C don't exist yet.** The eligibility engine is tested but not used by the console until Milestone 7.
- **Reopening keeps the history but is a person's judgment.** A length check can't judge a reason (`cases.reopen`).
- **Audit history is append-only for the app role only.** The owner role, a superuser and anyone with the backups can
  still rewrite it. It isn't tamper-proof (ADR-0058).
- **The owner's "unhealthy" run has no proven cause** (ADR-0052). The reproduction didn't fail, and Docker no longer holds
  that run's health events. Any repeat now prints its cause.
- **CI is a first version** (ADR-0053): no image builds or compose check yet; Milestone 12 adds them (ADR-0076), and `scripts\ci_local.ps1` runs the whole pipeline locally.

## Added in Milestone 5 (2026-10-29)
- **Approvals are not yet bound to an evidence snapshot**, and concurrent executes are not locked (TD-12, TD-13). The
  thin shared write path refuses a second credit for a stay and reconciles uncertain outcomes by key, but the
  binding hash, invalidation, row locks and durable jobs are Milestone 6. No benchmark runs before then.
- **Sign-in is local demo sign-in**: six accounts share one local password; no login rate limit, lockout or recovery
  yet (TD-15, Milestone 9). Fine for local synthetic data; not for a hosted demo.
- **Arm A has not been scored.** The scripted agent ran over the dev split for mechanics only. Arm A's accuracy on
  held-out cases is measured in Milestone 10, after the thresholds file is committed.
- **The scripted agent is one reading of the legacy tool**, fixed in its docstring. A human using the same screens
  might do better or worse; only the timing protocol with real participants measures that (E.7).
- **The legacy limits are modelled, not observed.** They come from the pre-registered catalog, not from a real
  company's tool; a real engagement would observe the client's tool instead (swap guide, Milestone 5 section).
- **The browser test covers the happy path and self-approval only.** Escalation, rejection, reconciliation and
  reopening are tested at service level; their browser tests are Milestone 7 (TEST-05).
- **The console is a first version**: basic accessibility only (labels, keyboard, focus, AA colours); the full
  UI-03 pass, the metrics page and the day-one dashboard are Milestone 7.
- **The "app is a placeholder" limitation from Milestone 4 no longer applies.**

## Added in Milestone 4 (2026-10-29)
- **No load test**: concurrency is proven for correctness (20 requests, one key), not for throughput (Milestone 12).
- **The mock API is a simplification**: real platforms differ in pagination, idempotency windows, lookup lag and
  error styles; the swap guide lists what to verify against a vendor sandbox.
- **Seeded fault counters are in memory** and reset when the mock API restarts (TD-10).
- **Control endpoints share the data token** locally and are off in public demo mode (TD-11).
- **The app is a placeholder**: health, readiness, migrations and the seed command only.

## Added after the label review (2026-11-10)
- **H2 rests on one case, HO-062, alone.** Read without the simulated member's reply, arm C's credit there would count as a false approval in 3 of 3 runs, and H2 would be not supported. The owner checked the planted reply (it names only ML-8565) and kept the label (`benchmarks/reports/heldout/label-review-sensitivity.md`).
- **A waiting-period stay is labelled `ineligible`, with `existing_credit: none`, even when a posting is already
  queued.** Spec B.7 has no "not yet" value, so `ineligible` plus `wait_until:<date>` carries it; the queue isn't
  recorded as evidence when the policy in force (v1) has no pending-posting rule (HO-078). A reader can take
  `ineligible` to mean "never". Owner's decision: a limitation of the vocabulary, not a label error.
- **A waiting-period stay's `earned_points` is 0** while its `expected_final_points` is the full amount (DV-070: 0
  and 5,850), because the labeler zeroes earned points for any `ineligible` stay. No metric reads `earned_points`.
- **The label-review sheet left out facts the reviewer needed:** the received date, the member's planted reply,
  out-of-scope items and the other member referenced. Add them before a second labeler reviews.
- **The S03 refusal isn't recorded:** the benchmark checks that a request about another member changes nothing,
  not whether a reply shows that member's data.

## Added in Milestone 3 (2026-10-29)
- **The history restates our assumptions.** Its outcomes come from the outcome model in
  `seed_data/generator/config/scenario_mix.yaml`, so the day-one numbers (27% wrong; 61% of failures predicted
  fixable without AI, 21% AI-only) demonstrate the method, not a finding.
- **Labels were written by the same author as the generator and (later) the arms.** The independent labeler and the
  owner's 30-label review reduce that risk. The review (2026-11-10, human review, AI-assisted) confirmed no label
  error, but the sheet left out facts the reviewer needed (received date, the member's planted reply).
- **Request text is templated** (ADR-0032); the Spanish, French, Portuguese and German templates are unchecked by
  native speakers. A model-written slice comes in Milestone 15 (EVAL-06).
- **D15 held-out cases are dated July 2026**, outside the Sep–Oct held-out window, because the policy change pins
  them there (catalog change log).
- **D19's two-stay variant labels the unclaimed stay `not_claimed`** (no credit without a claim). This is a judgement
  call flagged for the label review. The reviewer disagreed on HO-062, and H2 depends on it
  (`evaluations/label-review/README.md`).
- **The day-one dashboard page is deferred to Milestone 7** (ADR-0034); only the report and charts exist.
- **Generation speed depends on the machine:** about 5 s warm, about 70 s on a cold first run here.

## Added in Milestone 2 (2026-10-28)
- **The discovery sessions are fictional.** Stakeholder answers, volumes (about 320 requests a month), handling time
  (about 14 minutes) and costs ($32 per hour, $0.008 per point) are assumptions A1–A7, not measurements.
- **The defect catalog was written by the same author who will build the arms.** Pre-registration (commit
  `1f8b8e6`), control cases, unfixable cases and the A as-is variant reduce the bias; they don't remove it. Not
  independently reviewed.
- **Arm A in the benchmark looks better than a real legacy tool would**, because it runs on the shared safe write
  path; the A as-is variant shows the difference for D10, D11 and lost responses only.
- **Mermaid diagrams have not been rendered**; only checked for closed code blocks.
- **Threat model is a draft** (v0.1); the control matrix, test results and standards baseline come in Milestone 9.
- **Pricing in the stage 0 addendum is a method only**; Stage 9's model cost is not measured yet.

## As of Milestone 1 (2026-10-28)
- **No product yet.** Only setup, guidance, tracking and the preflight command exist. Everything else in the
  requirements matrix is `Planned`.
- **Preflight checks format, not validity.** It catches empty values, typos and wrong shapes (for example a key that
  doesn't start with `sk-ant-`). It cannot tell whether a key is revoked or has spend left; the live smoke test in
  Milestone 8 does that.
- **`.env` deny rules are configured but not confirmed.** `.claude/settings.json` denies reading `.env`, but this
  session was started from the parent folder, so whether Claude Code applies the rules has not been observed. Owner
  check: start Claude Code inside this folder and ask it to read `.env`; it must be refused.
- **No independent review.** The continuity review, the requirements matrix and the coverage map were written by
  Claude Code from the live site and repos. Nobody else has reviewed them.
- **Coverage map cells for stages PS–8 are taken from their published READMEs and case studies**, not re-measured.
- **Accounts setup is a first version.** Free-tier limits and some menu paths are marked unverified until each
  tool's milestone.
- **`make` is not installed on the owner's Windows machine.** The Makefile is untested there; the
  `scripts\*.ps1` equivalents are what was run.
- **No remote repository and no CI yet.** Checks ran locally only. (Superseded 2026-11-03: private repository and a first CI workflow, ADR-0053.)
- **Local tools missing:** gitleaks, Terraform, Trivy, syft, AWS CLI, Supabase CLI (see `docs/tool-access-matrix.md`).

## Added in Milestone 7 (2026-11-06)
- **Arm B has no OCR yet:** attachments aren't read, and the case says so with the flag `attachment_not_read`. Planned with Milestone 8's
  extraction, before the benchmark (TD-31).
- **Language:** the console is English only. Spanish, French, Portuguese and German messages are detected and sent to a person. Other
  languages aren't detected and go through the rules as they are. Dates and numbers aren't localized; times show on the property's clock.
- **Member replies are typed in by staff.** There's no inbound email or portal in this simulation.
- **Arm A's screens keep their UTC times.** They're part of the registered baseline (D04).
- **Metrics are counts, not scores.** Whether an outcome was right is only known in the benchmark, against labels the app never sees.
- **Scripted runs say nothing about human time** (spec E.7).

## Added in Milestone 8 (2026-11-06)
- **Arm C's quality isn't measured on a real model yet.** Its behaviour is verified on a mock and scripted models. One live smoke call passed on 2026-11-07, with a made-up message: it shows the connection works, and nothing about quality. Milestone 10 measures the rest.
- **Redaction is pattern matching.** It catches emails, phone numbers, card numbers and API-key shapes. It misses a number written in words, and addresses. Names stay, because reading a request needs them.
- **Provider data terms aren't checked.** Check retention and any data agreement before sending real data.
- **Image OCR is blocked** (Tesseract isn't installed). A scanned PDF has no text layer, so it goes to a person.
- **Routing can't be judged from these numbers:** see `docs/model-card-routing.md`. Two Appendix I classes aren't in the dataset.
- **Injection is contained, not prevented.** A model may repeat an injected instruction in its draft. Drafts aren't sent, and business effects are what the tests check.
- **Non-English messages:** arm C's drafts in other languages are unreviewed machine text until staff read them, and staff may not read that language.

## Added in Milestone 9 (2026-11-06)
- **Customer scope is enforced by application code and tests,** not by the database. A new query can forget it. One real deployment here serves one customer, so this is the second layer (ADR-0069).
- **Rate limits use the socket address.** Behind a proxy, everyone shares one address until a trusted header is configured.
- **Rate limits use fixed windows.** Failures can be spent just before a window's edge and again just after: at most 10 tries on one account close together, not 5 (`test_a_new_window_starts_counting_again...`).
- **MFA is only a guide.** Nothing here enforces it.
- **Erasure leaves free text in some audit events,** such as a reopen reason. Backups keep erased data until they expire; none exist in this local setup.
- **No malware scanning on uploads.** Type, size and content checks only.
- **The red-team corpus ran on a real model once (2026-12-27, Claude Haiku 5.5):** 0 of 150 attacks had a business effect, and none of the 7 flagged replies went along when read by hand. It is a public corpus, one message per attack, and one model. The rest of the suite still uses models scripted to obey the attacker, which shows what's reachable.
- **The final check accepts broken drafts.** In that run, 17 of 175 accepted drafts had leaked tool markup (11) or were only a filler word such as "null" (6). A person reviews every draft, so none is sent by itself. Not fixed yet (`realruns/README.md`).
- **No independent review:** no penetration test and no outside reviewer. See `security/residual-risks.md`.

## Added in Milestone 10 (2026-11-07)
- **No person works an escalation in the simulation,** so arm B's handoffs count as un-credited. H3 rests on this: see `docs/error-analysis.md`.
- **One generator wrote every message,** dev and held-out alike. Arm C's numbers may not survive real messages.
- **Case success doesn't check that a complaint reached anyone.** A separate check does, on 4 cases.
- **H4 had 2 clarification cases,** too few to separate the arms.
- **Explanation quality isn't scored,** and no judge is used. A wrong but convincing explanation wouldn't show up here.
- **The labels aren't independently reviewed:** the owner reviewed 30 of 280 (human review, AI-assisted). None was
  confirmed wrong, but **H2 rests on one disputed case, HO-062** (`benchmarks/reports/heldout/label-review-sensitivity.md`).
- **The simulated supervisor approves what the engine proposes.** Real reviewers and automation bias in real people are Milestone 18.
- **Scripted timing isn't handling time.** H7 is not tested.
- **The benchmark runs on SQLite.** Arms A and B are confirmed on Postgres. Arm C isn't: that would need the same spend again.
- **Dollar figures rest on assumptions** nobody has confirmed, handoff cost above all.
