/* Page exercises for sessions 2 to 6. Each LAB has groups of buttons and a pure run(choice), so node can test it. All of it is constructed. */
(function (root) {
  var good = function (tag, text) { return ["good", tag, text]; }, part = function (tag, text) { return ["part", tag, text]; }, bad = function (tag, text) { return ["bad", tag, text]; };
  var goods = function (lines) { return lines.filter(function (l) { return l[0] === "good"; }).length; };
  // The chance to see at least `least` failures in n bookings. n may be a fraction, so round it first.
  function chance(n, share, least) {
    n = Math.round(n);
    var none = Math.pow(1 - share, n), sum = 0, term = none;
    for (var i = 0; i < least && i <= n; i++) { sum += term; term = term * (n - i) / (i + 1) * share / (1 - share); }
    return Math.max(0, 1 - sum);
  }
  var LABS = {
    "line-lab": {
      groups: [["b", "Build", [["each", "Again for each place"], ["once", "Once"]]], ["n", "Call the package", [["latest", "\"latest\""], ["print", "By its fingerprint"]]], ["t", "Test it", [["own", "On my laptop"], ["place", "In a copy of the real system"]]], ["a", "Accounts", [["one", "One for everything"], ["two", "Test and live are separate"]]]],
      start: { b: "each", n: "latest", t: "own", a: "one" },
      run: function (c) {
        var lines = [
          c.b === "each" ? bad("Monday", "The calendar library got a new version at noon. The tested package has the old one, and the live package has the new one.") : good("Monday", "The calendar library got a new version at noon. Your package was built at ten, and it does not change any more."),
          c.n === "latest" ? bad("Tuesday", "Two people release on the same afternoon. \"latest\" is now the other person's package, and yours was approved.") : good("Tuesday", "Two people release on the same afternoon. Each approval names one fingerprint, so nothing is mixed up."),
          c.t === "own" ? part("Wednesday", "On your laptop, everything works. In the real system, the app may not read the table, and the first patient finds out.") : good("Wednesday", "The app may not read the table. The test finds it in the copy of the system, and no patient sees it."),
          c.a === "one" ? bad("Thursday", "A clean-up script for old test data runs in the wrong place. Now the real bookings are gone.") : good("Thursday", "A clean-up script for old test data runs in the test account. It cannot reach the real bookings.")
        ], n = goods(lines);
        return { ok: n === 4, stats: [[n + " of 4", "quiet days"], [4 - n, "days with trouble"]], lines: lines, say: n === 4 ? "Four quiet days. What you tested is what the patients get, and a mistake in test stays in test." : "" };
      }
    },
    "release-lab": {
      groups: [["who", "First, send it to", [[0.1, "10%"], [0.5, "50%"], [1, "Everybody"]]], ["wait", "Then wait", [[5, "5 min"], [30, "30 min"], [60, "60 min"]]], ["least", "Go back after", [[1, "1 failure"], [3, "3 failures"]]], ["tests", "Before any patient", [[0, "Nothing"], [60, "60 test bookings"]]], ["busy", "Bookings an hour", [[120, "120, small clinic"], [1200, "1,200, busy group"]]]],
      start: { who: 0.1, wait: 5, least: 1, tests: 0, busy: 120 },
      run: function (c) { // the new version fails for 5% of bookings; if nobody notices, it stays live for 3 hours
        var share = 0.05, n = c.busy * c.who * c.wait / 60, early = c.tests ? chance(c.tests, share, c.least) : 0, seen = chance(n, share, c.least);
        var through = (1 - early) * (1 - seen), hit = (1 - early) * (n * share + (1 - seen) * c.busy * 3 * share), ok = through <= 0.05 && hit < 3;
        var pct = through < 0.005 ? "under 1%" : Math.round(through * 100) + "%";
        var say = ok ? (c.tests ? "The test bookings find it before a patient does, in most cases. But they only find what they test, so still send a few patients first." : "You find it nearly always, and few patients pay for it.")
          : c.who === 1 && !c.tests ? "You will probably notice, because everybody is in the test. That is also the problem."
            : through > 0.5 ? (c.tests ? "Three failures are a lot to ask from so few bookings." : "You had " + Math.round(n) + (Math.round(n) === 1 ? " booking" : " bookings") + " on the new version. That is not enough to see a fault that hits one booking in twenty.")
              : through > 0.05 ? "Better, but it still gets through too often. What gives you more bookings to look at, without more patients?"
                : "You notice it nearly always. But while you wait, real patients pay for it. Can somebody else find it first?";
        return { ok: ok, stats: [[Math.round(n), (Math.round(n) === 1 ? "booking" : "bookings") + " on the new version"], [pct, "of the time, it gets through"], [hit < 0.95 ? "under 1" : Math.round(hit), "patients see an error, on average"]], say: say };
      }
    },
    "change-lab": {
      groups: [["x", "You change", [["memory", "App memory"], ["size", "Database size"], ["name", "Database name"], ["gone", "Remove the letters folder"]]], ["k", "The file protects data", [["no", "No"], ["yes", "Yes"]]], ["p", "Before you start", [["none", "Nothing"], ["look", "Look at a preview"], ["drift", "Preview that also sees changes by hand"]]]],
      start: { x: "name", k: "no", p: "none" },
      run: function (c) {
        var danger = c.x === "name" || c.x === "gone", lines = [
          c.x === "memory" ? good("Patients", "They notice nothing.") : c.x === "size" ? part("Patients", "The database is away for some minutes. Do it at night, and tell the clinics.") : c.x === "name" ? bad("Patients", "AWS makes a new, empty database, and the app uses it. Every booking seems to be gone.") : c.k === "yes" ? part("Patients", "The folder stays, but the file does not know it any more. Nobody looks after it now.") : good("Patients", "Nothing yet."),
          !danger ? good("The data", "It stays where it is.") : c.k === "yes" ? part("The data", c.x === "name" ? "The old database is still there, or a last copy of it. Somebody has to bring the bookings back." : "The letters are still there.") : c.x === "name" ? bad("The data", "The old database is deleted after the new one is ready. Its automatic copies go too.") : part("The data", "AWS cannot delete a folder that is not empty, so the change fails. If somebody empties it first, the letters are gone."),
          c.p === "none" ? bad("You", danger ? "You find out from the clinics." : "It went well. You could not know that before.") : c.p === "look" ? part("You", (danger ? "You see \"" + (c.x === "name" ? "Replacement: True" : "Remove") + "\", and you stop. " : "You see what will happen. ") + "What T. Okafor changed by hand last Friday is not in the preview.") : good("You", (danger ? "You see \"" + (c.x === "name" ? "Replacement: True" : "Remove") + "\", and you stop. " : "You see what will happen. ") + "You also see what T. Okafor changed by hand last Friday, and you ask why.")
        ];
        var ok = goods(lines) === 3;
        return { ok: ok, stats: [[danger ? "Yes" : "No", "data is in danger"], [c.p === "none" ? "No" : "Yes", "you can still stop"]], lines: lines, say: ok ? "This one can go. Now try the change of the name: with a preview, it is a short conversation. Without one, it is a long night." : "" };
      }
    },
    "repair-lab": {
      groups: [["n", "Repair at the same time", [["all", "All that have an alarm"], ["one", "One in each clinic"]]], ["m", "If many have an alarm", [["go", "Repair them too"], ["ask", "Stop and call a person"]]], ["t", "If it does not help", [["on", "Try again and again"], ["two", "Call after two tries"]]], ["u", "New update", [["all", "All servers tonight"], ["wave", "In waves, stop after 2 failures"]]]],
      start: { n: "all", m: "go", t: "on", u: "all" },
      run: function (c) {
        var lines = [
          c.n === "all" ? bad("Monday", "Three programs in Mill Lane are stuck. All three restart together, and the waiting room has no screen for five minutes.") : good("Monday", "Three programs in Mill Lane are stuck. They restart one after the other, and two screens go on."),
          c.m === "go" ? bad("Tuesday", "The database is away for ten minutes. Every server gets an alarm, and every server restarts, again and again. It takes an hour until all is calm.") : good("Tuesday", "The database is away for ten minutes. Every server has an alarm, so this is not about the servers. You get one call, and nothing restarts."),
          c.t === "on" ? part("Wednesday", "Station View 2 loses memory. It restarts every 16 minutes, all night. Nobody hears about it for a month.") : good("Wednesday", "Station View 2 loses memory. Two restarts, then a call: \"Restarting does not help for long.\""),
          c.u === "all" ? bad("Thursday", "The update does not work on five servers. In the morning, Mill Lane has one screen left.") : good("Thursday", "The update fails on two servers in the first wave. It stops, and eight servers still have the old, working version.")
        ], n = goods(lines);
        return { ok: n === 4, stats: [[n + " of 4", "quiet nights"], [lines.filter(function (l) { return l[0] === "bad"; }).length, "nights that the clinics noticed"]], lines: lines, say: n === 4 ? "Four quiet nights. The repair does the simple work, and it knows when to stop." : "" };
      }
    },
    "first-lab": {
      groups: [["a", "09:15. Bookings fail since a release at 09:00", [["read", "Read the logs"], ["back", "Go back to the old version"], ["fix", "Repair the code"]]], ["b", "09:30. No text messages, although you went back", [["again", "Go back one more version"], ["other", "Look for a second cause"], ["wait", "Wait, it will come back"]]], ["c", "09:42. Bookings are missing", [["restore", "Put the copy in place"], ["beside", "Restore beside, compare"], ["paper", "Ask patients to rebook"]]], ["d", "During all of it", [["quiet", "Tell people when it is over"], ["say", "Send a short message every 20 minutes"]]]],
      start: { a: "read", b: "again", c: "restore", d: "quiet" },
      run: function (c) {
        var lines = [
          c.a === "back" ? good("09:15", "By 09:23, bookings work again. The logs are still there, and now nobody is waiting while you read them.") : c.a === "read" ? part("09:15", "After 25 minutes, you know exactly what is wrong. In this time, more bookings failed.") : bad("09:15", "The repair is ready at 10:05. It has not been tested, and you are nervous."),
          c.b === "other" ? good("09:30", "Text messages do not come from this app. Somebody changed the network at 08:58. Two faults, one morning.") : c.b === "again" ? part("09:30", "Nothing changes, because the release was not the reason. Now you have two versions to explain.") : bad("09:30", "It does not come back. Tomorrow's patients get no reminder."),
          c.c === "beside" ? good("09:42", "You find the lost bookings, and you leave alone what patients changed this morning. Two people need a call.") : c.c === "restore" ? bad("09:42", "The lost bookings are back. Everything that patients booked, moved or cancelled since 08:59 is gone.") : part("09:42", "Some do. The others stand in the waiting room next week."),
          c.d === "say" ? good("The clinics", "\"Booking works again since 09:21. Text messages do not. Next news at 10:00.\" Reception can plan with that.") : bad("The clinics", "All four call you, one after the other. You explain it four times, and you repair nothing.")
        ], n = goods(lines);
        return { ok: n === 4, stats: [[n + " of 4", "good decisions"]], lines: lines, say: n === 4 ? "First stop the harm, then look for the reason. This is the hour that you will work through below." : "" };
      }
    }
  };
  if (typeof module !== "undefined") module.exports = LABS;
  if (typeof document === "undefined") return;
  Object.keys(LABS).forEach(function (id) {
    var box = document.getElementById(id), lab = LABS[id];
    if (!box) return;
    var c = Object.assign({}, lab.start);
    box.innerHTML = lab.groups.map(function (g, i) {
      return '<div class="lp-row" role="group" aria-label="' + g[1] + '"><b class="lp-name">' + g[1] + "</b>" + g[2].map(function (o, k) { return '<button type="button" class="lp-btn" data-g="' + i + '" data-v="' + k + '">' + o[1] + "</button>"; }).join("") + "</div>";
    }).join("") + '<div class="lp-stats"></div><div class="lab-lines" aria-live="polite"></div><p class="lp-say" aria-live="polite"></p>';
    function draw() {
      var o = lab.run(c);
      box.querySelectorAll("[data-g]").forEach(function (b) { var g = lab.groups[b.getAttribute("data-g")], on = c[g[0]] === g[2][b.getAttribute("data-v")][0]; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); });
      box.querySelector(".lp-stats").innerHTML = o.stats.map(function (s) { return '<div class="lp-stat"><b>' + s[0] + "</b><span>" + s[1] + "</span></div>"; }).join("");
      box.querySelector(".lab-lines").innerHTML = (o.lines || []).map(function (l) { return '<div class="lab-line ' + l[0] + '"><span class="lab-tag">' + l[1] + "</span><p>" + l[2] + "</p></div>"; }).join("");
      box.querySelector(".lp-say").textContent = o.say;
    }
    box.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; var g = lab.groups[b.getAttribute("data-g")]; c[g[0]] = g[2][b.getAttribute("data-v")][0]; draw(); });
    draw();
  });
})(typeof window !== "undefined" ? window : globalThis);
