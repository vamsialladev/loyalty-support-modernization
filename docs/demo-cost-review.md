# Why the demo hit its $10 cap in November, and the cheapest setup that still wakes in about 20 s

Owner's brief, 2026-11-30: the Cloud Run logs say "billing is disabled", and the account is open, so the $10 spend
cap was reached in November. Investigate read-only, then propose. **Nothing here has been changed or deployed.** The
commands in section 3 only read. Section 5's commands change things, and each needs the owner's approval.

## 0. Answered, 2026-12-01: the cap test kept running
Read-only, from Cloud Monitoring's "billable instance time" (`scripts/demo_billable_time.ps1`, November 2026):

| Service | Billable time in November | List price per second | About |
|---|---|---|---|
| `cap-test` (4 vCPU, 2 GiB, CPU always on) | **143,040 s (39.7 h)** | $0.000076 | **$10.87** |
| `loyalty-demo` (1 vCPU, 1 GiB, CPU always on) | 20,777 s (5.8 h) | $0.000020 | $0.42 |

- **The cap test was never deleted, and its keep-alive loop kept running.** Its request log holds 1,457 requests from
  2026-11-16 to 2026-11-28, every one from a `WindowsPowerShell` user agent, about every 5 minutes while the laptop
  was awake: the loop from hosting guide §5.3. Each request kept a 4 vCPU instance up. So section 5.2 below was
  wrong: deleting `cap-test` isn't tidiness, it's the fix.
- The cap was enforced on 2026-11-28 at 00:48 UTC; from then until the monthly reset on 2026-12-01, Cloud Run answered
  "The request failed because billing is disabled for this project" (HTTP 500). The demo has woken normally since
  2026-12-01 13:27 UTC.
- **The demo itself used about 4% of the cap.** At November's traffic, today's settings cost about $0.42 a month at
  list price, and $0 on the bill (inside the 240,000 free vCPU-seconds).
- The fix waits for the owner (it deletes a service):
  ```powershell
  gcloud run services delete cap-test --project PROJECT_ID --region us-east5
  ```

## 1. What can and can't have used the $10
- **Only Cloud Run counts.** The spend cap budget covers Cloud Run alone (`docs/hosting-cloud-run.md` §1). Artifact
  Registry, Logging, Secret Manager and Scheduler can't move it; they would show in the $5 alerts-only budget. So
  **the money was Cloud Run instance time** (CPU and memory), not storage or logs.
- **The cap counts usage before the free tier.** The cap test is the evidence: its usage was inside the free tier,
  yet the budget showed $1.45 (§3 of the hosting guide). So the free tier didn't protect the $10.
- **Instance-based billing bills idle time.** With `--no-cpu-throttling`, every second the instance is up is billed:
  the start, the visit, and **up to 15 idle minutes after the last request**. At 1 vCPU and 1 GiB that's $0.000020 a
  second at list price: **$0.072 an hour, or $1.73 a day if something keeps it awake.**

## 2. What's known, and what isn't
| Possible driver | Known? | Size at list price |
|---|---|---|
| **The cap test** (`cap-test`, 4 vCPU, 2 GiB, 2026-11-16/17) | Recorded: the budget showed **$1.45**; at its full rate, 15 hours would be about $4.10 | $1.45 to $4.10 |
| **The site's link checker** (lychee in vamsialla.com's CI, on every push and PR, fetching the wake page's `run.app/login` link) | Counted: **36 runs, 12 separate wakes** from 2026-11-27 18:21 UTC (more than 15 minutes apart) | about 12 × 15-20 min ≈ **$0.25** |
| **My own measurement and smoke runs** in Milestone 12 and LIVE-06 (cold-start timings after 15+ quiet minutes, `demo_smoke.py`) | Recorded in the verification log, not summed | a few dollars at most |
| **Visitors and crawlers** (the `run.app` URL is public in the README) | Unknown | $0.024 per 20-minute visit |
| **A case page left open** (it polls every 2 s while a job is active or a payment is "executing" or "unknown", so it can keep the instance up all day) | Unknown | up to $1.73 a day |
| **The daily reset** | Not a separate job: it runs inside the first start of the day, so a few extra seconds | cents a month |
| **Artifact Registry, Logging** | Can't count toward the Cloud Run cap | $0 against the cap |

**So far, about $2-6 of the $10 is explained.** The rest needs the owner's data. Section 3 reads it.

## 3. Read-only commands for the owner (nothing changes)
Replace `PROJECT_ID`. These read the project; they never change it. Request logs hold no personal data beyond the
user agent selected here: the IP address is left out on purpose.

1. Is the cap test still there?
   ```powershell
   gcloud run services list --project PROJECT_ID --region us-east5
   ```
2. The demo's current settings:
   ```powershell
   gcloud run services describe loyalty-demo --project PROJECT_ID --region us-east5 --format="yaml(spec.template.metadata.annotations,spec.template.spec.containers[0].resources)"
   ```
3. How many times the instance started in November. One line per start; each start bills at least about 15 minutes:
   ```powershell
   gcloud logging read 'resource.type="cloud_run_revision" AND resource.labels.service_name="loyalty-demo" AND textPayload:"demo startup: total until" AND timestamp>="2026-11-01T00:00:00Z"' --project PROJECT_ID --limit 5000 --format="value(timestamp)" > cloudrun-starts-nov.txt
   ```
4. Every request in November: when, what, the status and the user agent. Crawlers, link checkers and a polling tab
   show up here:
   ```powershell
   gcloud logging read 'resource.type="cloud_run_revision" AND resource.labels.service_name="loyalty-demo" AND log_id("run.googleapis.com/requests") AND timestamp>="2026-11-01T00:00:00Z"' --project PROJECT_ID --limit 100000 --format="csv(timestamp,httpRequest.requestMethod,httpRequest.requestUrl,httpRequest.status,httpRequest.userAgent)" > cloudrun-requests-nov.csv
   ```
5. **Billing → Reports:** November, service Cloud Run, grouped by SKU. Note the CPU and memory amounts (vCPU-seconds,
   GiB-seconds) and the day the cap was reached.
6. **Cloud Run → loyalty-demo → Metrics:** "Billable container instance time" for November. It shows which days the
   instance stayed up.

Send me the two files (they hold no secrets) and the numbers from 5 and 6. I'll attribute the $10 by source.

## 4. The options, with estimates (list price, 1 vCPU, 1 GiB; assumptions stated)
A "visit" here is a start of about 11 s (revision 00006, measured), 5 minutes of use, then the idle time.

| Setup | Billed per visit | Cost per visit | 100 visits a month | Visits before the $10 cap | Wake time |
|---|---|---|---|---|---|
| **Today:** instance-based, 15 idle minutes | about 1,210 s | $0.024 | $2.42 | about 410 | about 11 s (measured) |
| **A. Instance-based, and the app exits after 2 quiet minutes** (code, not built) | about 430 s | $0.009 | $0.86 | about 1,160 | about 11 s: the start doesn't change |
| **B. Request-based** (`--cpu-throttling`) | the start plus request time, about 30-60 s | about $0.001-0.002 | about $0.15 | thousands | should be unchanged (CPU is given during the start), **not measured** |

- **B is cheapest, but it breaks the worker.** With request-based billing the CPU is throttled between requests, so
  investigations and executions advance only while a request is in flight (hosting guide §2). A case page polls every
  2 s, so they would crawl along, and 60 s job leases may lapse. Not safe without the code from §2, or at least a test
  on a revision that takes no traffic.
- **A keeps the system as built** and cuts the idle part. It needs a small change: in the public demo only, the
  launcher stops after 2 minutes with no request and no queued or running job. It also needs one check on a throwaway
  service that Cloud Run starts a new instance on the next request after a clean exit. Not built: it waits for the
  owner's approval.
- **Under both,** something that requests the URL every few minutes (a crawler, a monitor, an open polling tab) still
  keeps the instance up. Section 3's request log is how to find it.

## 5. Proposed, cheapest first that keeps the system honest (each needs the owner's approval)
1. **Now, $0, no Cloud Run change:** the site's link checker no longer fetches the demo (`--exclude` for the `run.app`
   URL in vamsialla.com's `site-checks.yml`, in the same pull request as the wake page's "paused" message).
2. **Delete the cap test.** (Written before section 0's data, this said "tidiness, not money". It was the money: its
   keep-alive loop kept it up for 39.7 hours.)
   ```powershell
   gcloud run services delete cap-test --project PROJECT_ID --region us-east5
   ```
3. **Option A, then a measured month.** Build the idle exit (a pull request here, tests, $0), then deploy it with the
   same command as hosting guide §5.7, plus `--set-env-vars` adding `DEMO_IDLE_EXIT_MINUTES=2`. First, one check on
   a revision that takes no traffic:
   ```powershell
   gcloud run deploy loyalty-demo --project PROJECT_ID --region us-east5 --image "us-east5-docker.pkg.dev/PROJECT_ID/demo/loyalty-demo:NEW_SHA" --no-traffic --tag idle-exit-check --no-cpu-throttling --min-instances 0 --max-instances 1 --cpu 1 --memory 1Gi --concurrency 40 --timeout 300 --port 8080 --allow-unauthenticated --service-account "loyalty-demo-run@PROJECT_ID.iam.gserviceaccount.com" --set-secrets "DEMO_DATABASE_URL=demo-database-url:latest,APP_SECRET_KEY=app-secret-key:latest" --set-env-vars "PUBLIC_DEMO_MODE=true,AI_PROVIDER=mock,FEATURE_LIVE_AI=false,DEMO_MAX_CASES_PER_DAY=300,RATE_LIMIT_PER_MINUTE=120,APP_PROFILE=portfolio,LOG_LEVEL=INFO,DEMO_IDLE_EXIT_MINUTES=2" --startup-probe "httpGet.path=/healthz,httpGet.port=8080,periodSeconds=2,failureThreshold=150,timeoutSeconds=2"
   ```
   Then, when it passes, move traffic to it:
   ```powershell
   gcloud run services update-traffic loyalty-demo --project PROJECT_ID --region us-east5 --to-tags idle-exit-check=100
   ```
   **Expected: about $0.86 a month at 100 visits**, against $2.42 today, with the wake time unchanged (about 11 s).
   **Withdrawn on 2026-12-02:** Cloud Run restarted the container after each idle exit (section 7).
4. **Option B only with the code it needs** (hosting guide §2: jobs run inside requests, plus a scheduler). Not
   recommended for this demo.

**Not recommended:** lowering memory to 512 MiB (about 10% of the cost, with a risk of running out of memory with
three processes) until the memory metric shows the peak well under it; `--min-instances 1` ($52 a month at list
price).

## 6. The wake page while the demo is paused
When billing is disabled, Google refuses every request at once, without starting an instance. A cold start holds the
first request until the instance is ready (10-21 s measured). The wake page now uses that difference: **5 quick
refusals in a row, about 15 s, and it says "The demo is paused (monthly budget reached), please check back soon."
and stops** (`site/assets/demo-wake.js`; "later" became "soon" in Milestone 14). It can't read Google's reply, so it
infers "paused" from the timing; a visitor whose own network blocks the demo would see the same message.

Milestone 14 (LIVE-09) adds: "Open the demo now" stays disabled until the demo itself answers; at 90 s the page says
it's taking longer than usual (the first wake of the day took 89.8 s on 2026-12-01, before LIVE-07's fix); and an
offline mode (section 9) that never contacts the demo.

## 7. Recommended setup for December on (Milestone 14; each step needs the owner's approval)
**Measured on 2026-12-02, and it changes this section: the idle exit doesn't work on Cloud Run.** On the no-traffic
revision `loyalty-demo-00007-log`, each clean exit was followed by a new instance 1-12 s later with no request at
all: 5 exits and 5 restarts, until Cloud Run's own idle stop 11 minutes after the last request (verification log
M14-17 row 13). A Cloud Run service keeps an instance for its idle period whether the container exits or not, so
the "idle exit" row below is withdrawn, and traffic stayed on revision 00006. **Recommended now: Milestone 14's code
with `DEMO_IDLE_EXIT_MINUTES` left unset** (the faster daily reset, the tour, the refusal sample), at today's cost.
The deploy is the command below without `,DEMO_IDLE_EXIT_MINUTES=2` and with `--tag m14b-check`; it needs the
owner's approval.

**Recommended before the measurement (kept for the record): today's settings plus Milestone 14's code,** not request-based billing. Request-based billing would
starve the worker between requests (section 4, B). The measured wake is 9.2-13.7 s, under the 20 s target.

| Setup | Billed per visit (5 minutes of use) | 100 visits a month, list price | On the bill |
|---|---|---|---|
| Today, without the cap test | about 1,210 s | about $2.42 | $0 (inside the free tier) |
| ~~+ idle exit after 2 minutes (LIVE-08)~~ withdrawn: Cloud Run restarts the container (row 13) | not 430 s: Cloud Run kept an instance up for its own idle period | (was about $0.86) | $0 |
| November as measured (the demo alone, about 20 wakes) | 20,777 s in the month | $0.42 | $0 |

The deploy, after the cap test is deleted and Milestone 14 is merged. `NEW_SHA` is the merged commit's image, built
and pushed as in hosting guide §5.6. First a revision that takes no traffic, then a check, then the traffic:
```powershell
gcloud run deploy loyalty-demo --project PROJECT_ID --region us-east5 --image "us-east5-docker.pkg.dev/PROJECT_ID/demo/loyalty-demo:NEW_SHA" --no-traffic --tag m14-check --no-cpu-throttling --min-instances 0 --max-instances 1 --cpu 1 --memory 1Gi --concurrency 40 --timeout 300 --port 8080 --allow-unauthenticated --service-account "loyalty-demo-run@PROJECT_ID.iam.gserviceaccount.com" --set-secrets "DEMO_DATABASE_URL=demo-database-url:latest,APP_SECRET_KEY=app-secret-key:latest" --set-env-vars "PUBLIC_DEMO_MODE=true,AI_PROVIDER=mock,FEATURE_LIVE_AI=false,DEMO_MAX_CASES_PER_DAY=300,RATE_LIMIT_PER_MINUTE=120,APP_PROFILE=portfolio,LOG_LEVEL=INFO,DEMO_IDLE_EXIT_MINUTES=2" --startup-probe "httpGet.path=/healthz,httpGet.port=8080,periodSeconds=2,failureThreshold=150,timeoutSeconds=2"
```
The check: open the tagged URL the command prints, sign in, wait 3 quiet minutes, then open it again. It must start a
fresh instance and answer (the log shows `demo idle exit` then a new `Starting new instance`). Then:
```powershell
gcloud run services update-traffic loyalty-demo --project PROJECT_ID --region us-east5 --to-tags m14-check=100
```
Rollback, if anything looks wrong: `gcloud run services update-traffic loyalty-demo --project PROJECT_ID --region us-east5 --to-revisions loyalty-demo-00006-6mc=100`.

## 8. Monitoring and alerts
**Done on 2026-12-02 with the owner's approval** (verification log M14-17 rows 14-15): the email channel and the
alert policy exist (created through the Monitoring API, because the `alpha` and `beta` gcloud components aren't
installed). The Cloud Run-only alerts budget was refused, because Google allows one budget per project and service
scope beside the spend cap ("Overlap detected with existing cost view"). So the 50% and 90% alerts are on a
**project-wide** $10 budget, `loyalty-demo-alerts-10`. Cloud Run is the project's only spend, so it fires no later.
The commands below are kept for a rebuild.
**No uptime check against the demo.** Cloud Monitoring's uptime checks run every 1, 5, 10 or 15 minutes, from at
least three regions. Even at 15 minutes that's a request about every 5 minutes, so the instance would never go idle:
about **$52 a month** at list price, five times the cap, which would pause the demo within the first week.

Instead, an alert on what visitors actually saw. Log-match alerting policies are free today (Google says alerting
charges start no sooner than 2027-09-01, about $0.35 a condition a month after that):
1. An email channel (prints its name, `projects/PROJECT_ID/notificationChannels/CHANNEL_ID`):
   ```powershell
   gcloud beta monitoring channels create --project PROJECT_ID --display-name "Owner email" --type email --channel-labels "email_address=OWNER_EMAIL"
   ```
2. The alert, from the file in this repo (Cloud Run 5xx or 429, a failed start, or billing disabled; at most one
   email an hour):
   ```powershell
   gcloud alpha monitoring policies create --project PROJECT_ID --policy-from-file infrastructure/monitoring/demo-error-alert.json --notification-channels "projects/PROJECT_ID/notificationChannels/CHANNEL_ID"
   ```

**Budget alerts at 50% and 90% of the cap.** A spend cap budget's own alerts are fixed at 50%, 80% and 100% (Google's
Budget API reference), so 90% needs a second, alerts-only budget for Cloud Run at the same $10:
- **Console (simplest):** Billing → Budgets & alerts → Create budget. Name `loyalty-demo-cloud-run-alerts`, **Alerts
  only**, project `PROJECT_ID`, service **Cloud Run**, amount **$10**, thresholds **50%** and **90%** of actual
  spend, email billing admins.
- **Or gcloud** (enables the Budget API first; `CLOUD_RUN_SERVICE_ID` is shown in the console's Services filter):
  ```powershell
  gcloud services enable billingbudgets.googleapis.com --project PROJECT_ID
  gcloud billing budgets create --billing-account BILLING_ACCOUNT_ID --display-name "loyalty-demo-cloud-run-alerts" --budget-amount 10USD --calendar-period month --filter-projects "projects/PROJECT_ID" --filter-services "services/CLOUD_RUN_SERVICE_ID" --threshold-rule percent=0.5 --threshold-rule percent=0.9
  ```
  Beside the Cloud Run spend cap, Google refuses that one (overlap). What works, and what was created:
  ```powershell
  gcloud billing budgets create --billing-account BILLING_ACCOUNT_ID --display-name "loyalty-demo-alerts-10" --budget-amount 10USD --calendar-period month --filter-projects "projects/PROJECT_ID" --threshold-rule percent=0.5 --threshold-rule percent=0.9
  ```

## 9. When the free trial ends (about 2027-02-14, 75 days from 2026-12-01)
- **Cheapest way to keep it up: upgrade the billing account to a paid one** before the trial ends (Billing → Account
  overview → Upgrade). The free tier stays: at November's traffic the demo used 20,777 vCPU-seconds of the 240,000
  free a month, so the expected bill is **$0**, and the $10 spend cap still stops it at worst. Artifact Registry
  (184 MB of the 0.5 GB free), Secret Manager (2 secrets) and Logging stay in their free tiers. Delete old images
  if the registry passes 0.5 GB.
- **If not upgraded,** Google stops the project's resources at the trial's end. The wake page's offline mode is then
  the graceful exit: set `data-demo-offline` on the page's `<html>` element in vamsialla.com's copy (one line, one
  pull request) and it says the live demo is offline and links the case study (and the video once it exists),
  without contacting Cloud Run at all.
- **Before either,** record the demo's walkthrough video (Milestone 15, `docs/VIDEO_SCRIPT.md`), so the case study
  keeps a working demo whatever happens to the hosting.
