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
