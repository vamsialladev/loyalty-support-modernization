/* Wakes the Stage 9 live demo, then opens it (LIVE-06). Served from vamsialla.com as /assets/demo-wake.js.
 *
 * The demo runs on Cloud Run with at most one instance and none while idle, so a first visit waits while it starts.
 * Until the instance is ready, Google's front end can answer with its own page instead ("Error: Server Error. The
 * service you requested is not available yet. Please try again in 30 seconds.", HTTP 503). That page must never be
 * mistaken for the demo (found live, 2026-11-29).
 *
 * So this script doesn't fetch: a cross-site fetch can't read the reply, and Google's 503 looked like an answer. It
 * loads the demo's own stylesheet, /static/console.css, as a stylesheet that applies to print only, and removes it
 * again. A browser fires "load" only for a real stylesheet (200, text/css), and "error" for Google's HTML error page
 * or a refused connection. So "load" means the demo itself answered. Each try has its own query string, so a
 * cached copy can't count as awake. Never /healthz: Cloud Run answers paths ending in "z" itself.
 *
 * Paused (2026-11-30): when the month's spend cap is reached, Cloud Run's billing is disabled and Google's front end
 * refuses every request at once, without starting an instance (a GitHub Actions check saw 40 probes in a row fail
 * instantly, and the demo answered 503 to a plain client). A cold start is different: Cloud Run holds the first
 * request until the instance is ready (about 10-21 s measured), then answers. So several quick refusals in a row,
 * spanning about 15 s, mean "paused": the page says so and stops, instead of waiting for nothing.
 *
 * Milestone 14 (LIVE-09, 2026-12-01): "Open the demo now" stays disabled until the demo itself answers, so nobody is
 * sent to Google's error page by hand either; it comes back only once the demo is ready, or as a last resort after
 * the give-up time (this page's check could be wrong, for example on a network that blocks the demo's stylesheet).
 * At 90 s the page says it's taking longer than usual (the first wake of a day took 89.8 s on 2026-12-01). And with
 * data-demo-offline on <html>, for when the demo is retired, the page says so and never contacts the demo.
 */
(function () {
  "use strict";
  var link = document.getElementById("wake-link");
  if (!link || !document.createElement) { return; }  // no script support: the visible link still works
  var target = link.href;  // the demo's /login, in the HTML only, so there is one place to change it
  var probe = new URL("/static/console.css", target).href;
  var root = document.documentElement.dataset;
  var retryMs = Number(root.wakeRetryMs || 1000);  // the first wait; it doubles up to retryCapMs
  var retryCapMs = Number(root.wakeRetryCapMs || 8000);
  var slowMs = Number(root.wakeSlowMs || 90000);
  var giveUpMs = Number(root.wakeGiveUpMs || 300000);
  var attemptMs = 60000;  // Cloud Run can hold a request while the instance starts
  var fastMs = Number(root.wakeFastMs || 2000);  // a refusal quicker than this didn't wait for an instance to start
  var pausedAfter = Number(root.wakePausedAfter || 5);  // this many in a row (about 15 s at the default waits)
  var PAUSED = "The demo is paused (monthly budget reached), please check back soon.";
  var OFFLINE = "The live demo is offline.";

  function disable() {
    link.removeAttribute("href");  // not followable, by mouse or keyboard
    link.setAttribute("aria-disabled", "true");
  }

  function enable(label) {
    link.href = target;
    link.removeAttribute("aria-disabled");
    if (label) { link.textContent = label; }
  }

  disable();
  if (root.demoOffline !== undefined) {  // retired: say so, and never send a request to the demo
    var offline = document.getElementById("wake-offline");
    var waiting = document.getElementById("wake-status");
    var heading = document.querySelector("main h1");
    if (heading) { heading.textContent = "The live demo is offline"; }  // not "Waking…": nothing is starting
    if (waiting) { waiting.textContent = OFFLINE; }
    if (offline) { offline.hidden = false; }
    root.wakeState = "offline";
    return;
  }
  var fastInRow = 0;
  var started = Date.now();
  var status = document.getElementById("wake-status");
  var elapsed = document.getElementById("wake-elapsed");
  var slow = document.getElementById("wake-slow");
  var tries = 0;
  var done = false;

  var timer = window.setInterval(function () {
    var ms = Date.now() - started;
    if (elapsed) { elapsed.textContent = String(Math.floor(ms / 1000)); }
    if (slow && ms >= slowMs) { slow.hidden = false; }
  }, 1000);

  function finish(text) {
    done = true;
    window.clearInterval(timer);
    if (status) { status.textContent = text; }
  }

  function later() {
    var wait = Math.min(retryCapMs, retryMs * Math.pow(2, Math.max(0, tries - 1)));
    window.setTimeout(attempt, wait);
  }

  function attempt() {
    if (done) { return; }
    if (Date.now() - started >= giveUpMs) {
      finish("The demo didn't wake up. It may be paused for the month, or its host may be down. Try the link below later.");
      enable("Try opening the demo anyway");  // the last resort: this page's check may be what's wrong
      return;
    }
    tries += 1;
    var sent = Date.now();
    var sheet = document.createElement("link");
    var settled = false;
    function settle(awake) {
      if (settled) { return; }
      settled = true;
      window.clearTimeout(cutoff);
      if (sheet.parentNode) { sheet.parentNode.removeChild(sheet); }
      if (done) { return; }
      if (awake) {
        finish("Ready. Opening the demo…");
        enable();
        root.wakeState = "ready";
        window.location.replace(target);
      } else if (Date.now() - sent < fastMs && ++fastInRow >= pausedAfter) {
        finish(PAUSED);  // refused at once, again and again: nothing is starting
        if (slow) { slow.hidden = false; }
        root.wakeState = "paused";  // the link stays disabled: nothing is there to open
      } else {
        if (Date.now() - sent >= fastMs) { fastInRow = 0; }  // it waited: something may be starting
        later();  // Google's "not available yet" page, a refused connection or a timeout: still waking
      }
    }
    var cutoff = window.setTimeout(function () { settle(false); }, attemptMs);
    sheet.rel = "stylesheet";
    sheet.media = "print";  // fetched and checked, never applied to this page on screen
    sheet.onload = function () { settle(true); };
    sheet.onerror = function () { settle(false); };
    sheet.href = probe + "?wake=" + started + "-" + tries;
    document.head.appendChild(sheet);
  }

  attempt();
})();
