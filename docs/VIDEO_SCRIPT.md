# Video script: Loyalty Support Modernization, the live demo (about 2.5 minutes)

I record this myself, in my own voice, over a screen recording of the live demo. If an AI voice is ever used
instead, the video and this file say "AI-narrated". Setup and tips: `RECORDING_GUIDE.md` in my portfolio folder.
Read it twice, then talk from the bullets. `/` marks a natural pause. Aim for 140-160 words a minute.

**Before recording:** open https://vamsialla.com/loyalty-demo.html two minutes early, so the demo is awake and the
queue holds today's sample cases. Browser zoom 125%. The demo uses mock AI and synthetic data, so nothing here costs
a model call. Do the steps in this order: the approval path changes Clara Kowalski's case, and the daily reset puts
it back the next day.

## Shot list

| Time | On screen | What I say |
|---|---|---|
| 0-12 s | The wake page, then the sign-in page | This is a support console for a hotel group's loyalty program. / Simulated client, synthetic data. / It sleeps when nobody's using it, so this page wakes it first. |
| 12-30 s | **Try it as an agent**, then the queue with its sample cases | I'm signed in as an agent. / Each case here is a member saying their points never arrived. / Each one has a note that says what to try. |
| 30-60 s | Clara Kowalski's case: **Investigate**, then **Request adjustment** | Clara stayed at Beach Resort and wasn't credited. / Investigate pulls the member, the stay and the ledger. / The rules work out what's owed: 14,840 points. / I request the adjustment, / and nothing posts yet. |
| 60-82 s | **Sign out**, **Try it as a supervisor**, Approvals: **Approve**, then **Execute adjustment** | Money-like actions need a second person. / As the supervisor I approve it, / then execute it. / The posting goes out once, with an idempotency key, / and the case is resolved. |
| 82-102 s | Thomas Costa's case: **Investigate** | Not every claim gets points. / Thomas booked through a travel agent. / The policy says those stays don't earn, / so the rules refuse, and show the rule they used. / There's no button to ask anyway. |
| 102-122 s | Michael Ortega's case: **Investigate**, the AI notes and draft reply | This one adds an AI reading: notes and a draft reply. / Here the AI is a mock. / Either way, the model never decides the amount. / The rules do. |
| 122-140 s | The guided tour's last step; then the case study's results | Two controls aren't in this public demo on purpose: / the kill switch and break-glass. / They're tested in CI. / And when I measured prompt caching, / cost per case fell 26 percent, with 78 of 80 cases right either way. |
| 140-152 s | The case study page, then the GitHub repository | The case study and the code are linked below. / Everything you saw is open source. |

## Exact inputs

| # | Page | Do exactly |
|---|---|---|
| 1 | Sign-in | **Try it as an agent** |
| 2 | Queue | Open Clara Kowalski's case |
| 3 | Case | **Investigate**; wait for the result; **Request adjustment** |
| 4 | Any page | **Sign out**, then **Try it as a supervisor** |
| 5 | Approvals | Open the pending request: **Approve**, then **Execute adjustment** |
| 6 | Queue | Open Thomas Costa's case: **Investigate** |
| 7 | Queue | Open Michael Ortega's case: **Investigate** |

Checked by `tests/test_video_script.py`: every button above exists in the console's templates, every case is a demo
sample, the shot times run from 0 s to 152 s without a gap (120-180 s), and every number quoted is in
`docs/m13-results.md` or `tests/test_demo_samples.py`. The flows themselves are the sample tests (approval to a
posting of 14,840 points; the refusal; the AI reading).

Proof points: prompt caching 26.0% lower cost per case, case success 78 of 80 with and without caching, 0 false
approvals in all six runs (`docs/m13-results.md`).

## LinkedIn caption (one sentence)

I built a loyalty support console where the AI can draft and explain, but only the rules decide the points and a
second person approves every posting.

## AI narration (used in docs/video/demo-ai-voice.mp4)

Until I record my own voice, the demo video (2:24) is narrated by an AI voice (Kokoro `af_heart`, local) and labelled "AI-narrated" on screen and here. It was recorded from the live demo (mock AI, synthetic data), the case study and the GitHub repository with Playwright; the captions are the narration, timed to the voice. `/` marks a pause.

**What the take shows (recorded 2026-12-03 UTC, revision `loyalty-demo-00008-yax`):** the steps above, and one
thing the narration doesn't mention. The first take stopped right after **Request adjustment** (a bug in my recording
script, not the app). So, as the supervisor, I rejected that request with the reason "Video recording interrupted before
approval; the take is recorded again" and reopened the case. The rejected request, the reopening and their reason
show in Clara's adjustment section and timeline. I kept them rather than wait for the daily reset: the audit trail
is the point. The storyboard is `video-kit/storyboards/loyalty_support_modernization.py` in my local tools folder.

| Step | Narration |
|---|---|
| intro | This is a support console for a hotel group's loyalty program. / It's a simulated client, and all the data's made up. / It sleeps when nobody's using it, so this page wakes it first. / The AI here is a mock, so a visit never calls a real model. |
| agent | I'm signed in as an agent, and a short tour walks through the demo. / Each case in the queue is a member saying their points never arrived, / and each one has a note that says what to try. |
| clara | Clara stayed at Beach Resort and wasn't credited. / Investigate pulls the member, the stay and the ledger. / The rules work out what's owed: fourteen thousand, eight hundred and forty points. |
| request | I request the adjustment, / and nothing posts yet. |
| supervisor | Money-like actions need a second person. / As the supervisor, I approve it, / then execute it. |
| posted | The posting goes out once, with an idempotency key, / and the case is resolved. |
| audit | Every step lands in an audit trail, / and the app's own database role can't change or delete it. |
| thomas | Not every claim gets points. / Thomas booked through a travel agent. / The policy says those stays don't earn, / so the rules refuse, and show the rule they used. / There's no button to ask anyway. |
| policy | Each citation opens the exact policy section. |
| michael | This one adds an AI reading: notes and a draft reply. / Here the AI is a mock. / Either way, the model never decides the amount. / The rules do. |
| controls | Two controls aren't in this public demo, on purpose: / the kill switch and break-glass. / They're tested in CI instead. |
| results | And when I measured prompt caching, / cost per case fell twenty-six percent, / with seventy-eight of eighty cases right either way. |
| code | The case study and the code are linked below. / All of it is open source. |
