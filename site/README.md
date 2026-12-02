# Wake page for vamsialla.com (LIVE-06)

The live demo sleeps when nobody uses it. Its first page takes about 10 seconds after a quiet spell, longer on the
first visit of the day, when the daily reset runs (verification log, Milestone 12, row 47). This page shows
"Starting the live demo (~10 s)…" during that wait. It asks the demo for `/login` and opens it when it answers.

| File | Goes to (on vamsialla.com) | What it is |
|---|---|---|
| `loyalty-demo.html` | `/loyalty-demo.html` | The page. Its head, header, footer, theme check and GoatCounter check are copied byte for byte from the site's `now.html`, so the two inline-script hashes in its CSP are the site's own |
| `assets/demo-wake.js` | `/assets/demo-wake.js` | The waiting logic. No inline script, so the CSP needs no new hash |

## Install (the owner's step; nothing here publishes anything)
1. Copy both files into `vamsi-portfolio` at the paths above.
2. **CSP:** this page's `connect-src` adds `https://loyalty-demo-1023835827965.us-east5.run.app`. The site's rule
   says a new connection goes into the CSP on every page, so add it to the other pages too, or keep it on this page
   only and record why. It's only needed here.
3. Point the Stage 9 "(live)" link at `/loyalty-demo.html` instead of the `run.app` address.
4. Run the site's own checks before pushing: `python scripts/site_sync.py --check` (passes with this page added,
   checked 2026-11-27 on a copy of the site), html-validate, lychee and Lighthouse.

## What it does in each state (Milestone 14, LIVE-09)
- **Waking:** it loads the demo's own `/static/console.css` as a print-only stylesheet, again and again. Only the demo
  itself answers with real CSS, so Google's "not available yet" page never counts as awake. **"Open the demo now"
  stays disabled** (no `href`, `aria-disabled="true"`) until then.
- **Slow:** at 90 s it says "This is taking longer than usual" and keeps trying.
- **Paused:** 5 instant refusals in a row (about 15 s) mean the month's spend cap was reached. It says "The demo is
  paused (monthly budget reached), please check back soon." and stops; the button stays off.
- **Gave up:** after 5 minutes it stops, and the button comes back as "Try opening the demo anyway", in case this
  page's check is what's wrong (a network that blocks the stylesheet).
- **Offline:** with `data-demo-offline` on `<html>`, it says the live demo is offline, links the case study, and
  never contacts Cloud Run. For when the demo is retired (`docs/demo-cost-review.md` section 9).
- It never asks for `/healthz`: Cloud Run answers some paths ending in `z` itself (verification log, M12 row 43).
- The site's stylesheet needs `.btn[aria-disabled="true"]` styled as disabled (in the vamsialla.com copy).

Tests: `tests/test_demo_wake_page.py`: the static rules, and browser tests that fake a sleeping, slow, paused and
retired demo.