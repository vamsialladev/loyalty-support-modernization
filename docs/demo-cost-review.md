# Why the demo hit its $10 cap in November, and the cheapest setup that still wakes in about 20 s

Owner's brief, 2026-11-30: the Cloud Run logs say "billing is disabled", and the account is open, so the $10 spend
cap was reached in November. Investigate read-only, then propose. **Nothing here has been changed or deployed.** The
commands in section 3 only read. Section 5's commands change things, and each needs the owner's approval.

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
2. **If section 3 shows the cap test still exists,** delete it. It's idle at min-instances 0, so this is tidiness,
   not money:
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
4. **Option B only with the code it needs** (hosting guide §2: jobs run inside requests, plus a scheduler). Not
   recommended for this demo.

**Not recommended:** lowering memory to 512 MiB (about 10% of the cost, with a risk of running out of memory with
three processes) until the memory metric shows the peak well under it; `--min-instances 1` ($52 a month at list
price).

## 6. The wake page while the demo is paused
When billing is disabled, Google refuses every request at once, without starting an instance. A cold start holds the
first request until the instance is ready (10-21 s measured). The wake page now uses that difference: **5 quick
refusals in a row, about 15 s, and it says "The demo is paused (monthly budget reached), please check back later."
and stops** (`site/assets/demo-wake.js`). It can't read Google's reply, so it infers "paused" from the timing; a
visitor whose own network blocks the demo would see the same message.
