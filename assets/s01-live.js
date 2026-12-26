/* Set the alarm for one week. run() is pure, so node can test it. The week is the one from the drill (week.js). */
(function (root) {
  var DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], DAY = 288;
  var FAULTS = [["bad release", 408, 417], ["silence", 962, 972], ["slow leak", 1308, 1350]];
  var CHOICE = [
    ["limit", "Too many errors", [["3", "3%"], ["5", "5%"], ["10", "10%"]]],
    ["wait", "Bad 5-minute steps", [["1,1", "1 of 1"], ["3,3", "3 of 3"], ["3,5", "3 of 5"], ["12,12", "12 of 12"]]],
    ["least", "Quiet times", [["1", "Count every request"], ["20", "Only with 20 requests or more"]]],
    ["none", "No numbers", [["good", "That is fine"], ["bad", "That is bad"], ["test", "Watch a test booking"]]]
  ];
  function read(text) { return text.split(",").map(function (s) { var p = s.split("."); return s === "x" ? { n: null, e: null, test: null } : { n: s ? +p[0] : null, e: s ? +p[1] : null, test: 1 }; }); }
  function states(marks, m, n) { return marks.map(function (_, i) { var k = 0; for (var j = Math.max(0, i - n + 1); j <= i; j++) k += marks[j] ? 1 : 0; return k >= m; }); }
  function run(c, week) {
    var w = c.wait.split(",").map(Number), least = +c.least, limit = +c.limit;
    var on = states(week.map(function (r) { return r.n === null || r.n < least ? c.none === "bad" : 100 * r.e / r.n >= limit; }), w[0], w[1]);
    if (c.none === "test") { var s = states(week.map(function (r) { return r.test === null; }), 2, 2); on = on.map(function (a, i) { return a || s[i]; }); }
    var out = { calls: [], found: {}, nothing: 0, slowest: 0 };
    on.forEach(function (a, i) {
      if (!a || (i && on[i - 1])) return;
      var f = FAULTS.filter(function (x) { return i >= x[1] && i < x[2]; })[0];
      out.calls.push([i, !!f]);
      if (!f) out.nothing++; else if (!(f[0] in out.found)) { out.found[f[0]] = (i - f[1] + 1) * 5; out.slowest = Math.max(out.slowest, out.found[f[0]]); }
    });
    return out;
  }
  function say(c, o) {
    var missed = FAULTS.filter(function (f) { return !(f[0] in o.found); }).map(function (f) { return f[0]; });
    if (missed.indexOf("silence") >= 0) return "On Thursday from 08:10, nobody could book. Nothing was measured, so there were no errors to count" + ", and nobody was called." + (missed.length > 1 ? " Also missed: the " + missed.filter(function (m) { return m !== "silence"; }).join(" and the ") + "." : "");
    if (missed.length) return "Missed: the " + missed.join(" and the ") + ". " + (c.wait === "12,12" ? "Waiting for a full hour of bad numbers is too long for a fault that takes 45 minutes." : "The limit is too high for a small fault that lasts for hours.");
    if (!o.nothing) return "All three faults, and no call for nothing. The longest wait was " + o.slowest + " minutes." + (o.slowest > 30 ? " Can you make it shorter?" : "");
    if (c.none === "bad") return "Every fault was found, but at night it is normal that nobody books. The phone rang " + o.nothing + " times for nothing. After a few weeks, people stop answering.";
    if (c.least === "1") return "Every fault was found. But at three in the morning, one error in two requests is already 50%.";
    return "Every fault was found, with " + o.nothing + (o.nothing === 1 ? " call" : " calls") + " for nothing. " + (c.wait === "1,1" ? "One bad step often repairs itself." : "Nearly there.");
  }
  if (typeof module !== "undefined") module.exports = { run: run, say: say, read: read, CHOICE: CHOICE, FAULTS: FAULTS };
  if (typeof document === "undefined") return;
  var box = document.getElementById("alarm-lab");
  if (!box) return;
  var week = read(root.WEEK), c = { limit: "5", wait: "1,1", least: "1", none: "good" };
  box.innerHTML = CHOICE.map(function (g) {
    return '<div class="lp-row" role="group" aria-label="' + g[1] + '"><b class="lp-name">' + g[1] + "</b>" + g[2].map(function (o) { return '<button type="button" class="lp-btn" data-g="' + g[0] + '" data-v="' + o[0] + '">' + o[1] + "</button>"; }).join("") + "</div>";
  }).join("") + '<div class="week" role="img"></div><div class="week-hours"><em></em><span><u style="text-decoration:none">00:00</u><u style="text-decoration:none">12:00</u><u style="text-decoration:none">24:00</u></span></div><div class="week-key"><span class="band">Something is really wrong</span><span class="hit">A useful call</span><span>A call for nothing</span></div><div class="lp-stats"></div><p class="lp-say" aria-live="polite"></p>';
  function draw() {
    var o = run(c, week), found = Object.keys(o.found).length, pc = function (i) { return (100 * i / DAY).toFixed(2) + "%"; };
    box.querySelectorAll("[data-g]").forEach(function (b) { var on = c[b.getAttribute("data-g")] === b.getAttribute("data-v"); b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); });
    var wk = box.querySelector(".week"); wk.setAttribute("aria-label", found + " of 3 faults found, " + o.nothing + " calls for nothing in one week");
    wk.innerHTML = DAYS.map(function (d, k) {
      var here = function (i) { return i >= k * DAY && i < (k + 1) * DAY; };
      return '<div class="week-row"><span>' + d + '</span><div class="week-bar">' + FAULTS.filter(function (f) { return here(f[1]); }).map(function (f) { return '<i style="left:' + pc(f[1] - k * DAY) + ";width:" + pc(f[2] - f[1]) + '"></i>'; }).join("") +
        o.calls.filter(function (x) { return here(x[0]); }).map(function (x) { return '<b class="' + (x[1] ? "hit" : "") + '" style="left:' + pc(x[0] + 1 - k * DAY) + '"></b>'; }).join("") + "</div></div>";
    }).join("");
    box.querySelector(".lp-stats").innerHTML = [[found + " of 3", "real faults found"], [o.calls.length, "calls in the week"], [o.nothing, "calls for nothing"], [found ? o.slowest + " min" : "-", "longest wait for a call"]].map(function (s) { return '<div class="lp-stat"><b>' + s[0] + "</b><span>" + s[1] + "</span></div>"; }).join("");
    box.querySelector(".lp-say").textContent = say(c, o);
  }
  box.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; c[b.getAttribute("data-g")] = b.getAttribute("data-v"); draw(); });
  draw();
})(typeof window !== "undefined" ? window : globalThis);
