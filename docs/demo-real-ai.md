# Real AI in the public demo (AI-18, Milestone 17): built, tested with mocks, **off**

The public demo runs mock AI. Milestone 17 adds "Try with real AI" on the demo's arm C sample case only, behind
`DEMO_REAL_AI`, which stays **off** until the owner sets a key and says yes. No model has been called for it.

## What it does when on
- **Where:** the button appears only on the demo's own arm C sample case (Michael Ortega's), never on a visitor's case.
- **Daily cap:** $0.50 a day for all visitors together (`DEMO_REAL_AI_DAILY_USD` can lower it, never raise it). The
  harness reserves each model call's worst-case cost against what's left before calling.
- **Per visitor:** 3 runs an hour and 10 a day per demo session.
- **At the cap:** the run goes to the mock, and the page says "Today's real-AI budget is used up, so this one runs
  on the mock." The worker checks the cap again when the job starts, and the case's timeline records
  `real_ai_run` or `real_ai_fallback` with the reason.
- **On screen:** "Real AI today: $X of $0.50 used."
- **The key** reaches the worker process only; the launcher strips it from the web app and the mock API.

## Cost
At most **$0.50 a day, about $15 a month**, whatever the traffic. One arm C run measured about $0.0017 on Claude Haiku
5.5 (`docs/m13-results.md`, without caching), so the cap allows roughly 290 runs a day.

## Turning it on (the owner's steps; each needs the owner's yes)
1. In Google Cloud console → Secret Manager, create a secret `anthropic-api-key` and paste the key **there** (never
   in chat, a file or a command). Then give the demo's service account access:
   ```powershell
   gcloud secrets add-iam-policy-binding anthropic-api-key --project PROJECT_ID --member="serviceAccount:loyalty-demo-run@PROJECT_ID.iam.gserviceaccount.com" --role="roles/secretmanager.secretAccessor"
   ```
2. In the Anthropic Console, set a monthly spend limit on that key's workspace (for example $20): a second stop
   outside this code.
3. Turn it on for the running service (a new revision; the $10 Cloud Run cap is separate and unchanged):
   ```powershell
   gcloud run services update loyalty-demo --project PROJECT_ID --region us-east5 --update-env-vars "DEMO_REAL_AI=true,AI_PROVIDER=anthropic,ANTHROPIC_MODEL=claude-haiku-5-5,DEMO_REAL_AI_DAILY_USD=0.50" --update-secrets "ANTHROPIC_API_KEY=anthropic-api-key:latest"
   ```
4. **Turning it off** (any time; the next request runs on the mock):
   ```powershell
   gcloud run services update loyalty-demo --project PROJECT_ID --region us-east5 --update-env-vars "DEMO_REAL_AI=false,AI_PROVIDER=mock" --remove-secrets "ANTHROPIC_API_KEY"
   ```

## Limits, stated plainly
- **Per visitor means per session.** Visitors share the demo accounts, so the session is the only visitor identity;
  signing in again starts a new one. The shared daily cap is what bounds the money.
- **A run that starts under the cap can stop early** when the next call wouldn't fit what's left; the page then shows
  the rules result, as with any stopped AI run.
- **Tested with mocks only:** `tests/test_demo_real_ai.py` (a fake not-mock runtime; a dummy key in one test of the
  switch). The first real run would be the owner's.
