/* UniRecords - motion (GSAP 3, served from 'self': static/vendor/gsap.min.js).
 * Presentation only, no security logic. Motion explains what is on the screen:
 *   - one entrance per page: sections rise 10px with a short stagger;
 *   - figures count up to their value, bars grow to their length.
 * Nothing loops. Users who prefer reduced motion get the final state at once
 * (theme.js does not mark the page, and gsap.matchMedia skips the timeline).
 */
(function () {
  "use strict";
  var root = document.documentElement;
  function reveal() { root.classList.remove("js-motion"); }
  if (!window.gsap || !root.classList.contains("js-motion")) { reveal(); return; }
  var gsap = window.gsap;
  var EASE = "power3.out";          // close to the CSS curve cubic-bezier(.22, 1, .36, 1)

  var seen = new Set();
  function pick(selector) {          // each element is animated by one group only
    return Array.prototype.filter.call(document.querySelectorAll(selector), function (el) {
      if (seen.has(el)) return false;
      seen.add(el);
      return true;
    });
  }
  function each(n, step, max) { return Math.min(step, max / Math.max(n, 1)); }

  gsap.matchMedia().add("(prefers-reduced-motion: no-preference)", function () {
    try {
      var sections = pick(".content > *:not(.board), .board-main > .block, .board-side, [data-enter]");
      var cards = pick(".stagger > *");
      var rows = pick("[data-row]");
      var fills = Array.prototype.slice.call(document.querySelectorAll(".meter .fill, .seat-bar .fill"));
      var counts = Array.prototype.slice.call(document.querySelectorAll(".stat-value[data-count]"));

      var hidden = sections.concat(cards, rows);
      if (hidden.length) gsap.set(hidden, { autoAlpha: 0 });
      if (fills.length) gsap.set(fills, { scaleX: 0 });
      reveal();

      var tl = gsap.timeline({ defaults: { ease: EASE, duration: 0.5 } });
      if (sections.length) tl.fromTo(sections, { y: 10 }, { autoAlpha: 1, y: 0, stagger: each(sections.length, 0.06, 0.36), clearProps: "transform" }, 0);
      if (cards.length) {
        tl.fromTo(cards, { y: 8 }, { autoAlpha: 1, y: 0, duration: 0.45, stagger: each(cards.length, 0.05, 0.3),
                                     clearProps: "transform" }, 0.12);
      }
      if (rows.length) {
        tl.fromTo(rows, { y: 4 }, { autoAlpha: 1, y: 0, duration: 0.4, stagger: each(rows.length, 0.035, 0.45),
                                    clearProps: "transform" }, 0.2);
      }
      if (fills.length) {
        tl.to(fills, { scaleX: 1, duration: 0.7, ease: "power2.out", stagger: each(fills.length, 0.04, 0.4),
                       clearProps: "transform" }, 0.3);
      }

      // figures count up to the value rendered by the server
      counts.forEach(function (el) {
        var target = parseFloat(el.getAttribute("data-count"));
        var decimals = parseInt(el.getAttribute("data-decimals") || "0", 10);
        var finalText = el.textContent;
        if (!isFinite(target)) return;
        var state = { v: 0 };
        el.textContent = (0).toFixed(decimals);
        tl.to(state, { v: target, duration: 0.9, ease: "power2.out",
                       onUpdate: function () { el.textContent = state.v.toFixed(decimals); },
                       onComplete: function () { el.textContent = finalText; } }, 0.15);
      });

    } catch (e) {
      // never leave the page hidden because of a presentation error
      gsap.set(document.querySelectorAll("[style]"), { clearProps: "visibility,opacity,transform" });
      reveal();
    }
  });
})();
