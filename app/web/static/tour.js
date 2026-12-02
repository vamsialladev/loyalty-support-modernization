/* The public demo's guided tour (LIVE-13). Without this script the tour is a plain list. With it: one step at a time,
 * Back and Next buttons, Left and Right arrow keys, Escape hides it, and "Show the tour" brings it back. The step and
 * the hidden state are remembered in this browser (localStorage, in a try: private modes may refuse it). No inline
 * script or style, so the console's CSP stays "script-src 'self'".
 */
(function () {
  "use strict";
  var tour = document.getElementById("tour");
  var show = document.getElementById("tour-show");
  if (!tour) { return; }
  var steps = Array.prototype.slice.call(tour.querySelectorAll("li[data-step]"));
  if (!steps.length) { return; }
  var KEY = "loyaltyDemoTour";

  function load() { try { return window.localStorage.getItem(KEY); } catch (e) { return null; } }
  function save(value) { try { window.localStorage.setItem(KEY, value); } catch (e) { /* not remembered */ } }

  var controls = document.createElement("div");
  controls.className = "tour-controls";
  var back = document.createElement("button");
  back.type = "button"; back.textContent = "Back"; back.className = "link";
  var counter = document.createElement("span");
  counter.className = "tour-count"; counter.setAttribute("aria-live", "polite");
  var next = document.createElement("button");
  next.type = "button"; next.className = "tour-next";
  var hide = document.createElement("button");
  hide.type = "button"; hide.textContent = "Hide the tour"; hide.className = "link";
  controls.appendChild(back); controls.appendChild(counter); controls.appendChild(next); controls.appendChild(hide);
  tour.appendChild(controls);
  tour.classList.add("tour-js");

  var saved = load();
  var current = Math.min(Math.max(Number(saved) || 0, 0), steps.length - 1);

  function render() {
    steps.forEach(function (step, i) { step.hidden = i !== current; });
    counter.textContent = "Step " + (current + 1) + " of " + steps.length;
    back.disabled = current === 0;
    next.textContent = current === steps.length - 1 ? "Done" : "Next";
    save(String(current));
  }

  function setHidden(hidden) {
    tour.hidden = hidden;
    if (show) { show.hidden = !hidden; }
    if (hidden) { save("hidden"); } else { render(); }
  }

  back.addEventListener("click", function () { if (current > 0) { current -= 1; render(); } });
  next.addEventListener("click", function () {
    if (current < steps.length - 1) { current += 1; render(); next.focus(); } else { setHidden(true); if (show) { show.focus(); } }
  });
  hide.addEventListener("click", function () { setHidden(true); if (show) { show.focus(); } });
  if (show) { show.addEventListener("click", function () { current = 0; setHidden(false); next.focus(); }); }
  tour.addEventListener("keydown", function (event) {
    if (event.key === "Escape") { setHidden(true); if (show) { show.focus(); } }
    else if (event.key === "ArrowRight" && current < steps.length - 1) { current += 1; render(); }
    else if (event.key === "ArrowLeft" && current > 0) { current -= 1; render(); }
  });

  if (saved === "hidden") { setHidden(true); } else { render(); }
})();
