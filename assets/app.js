(function () {
  var KEY = "m55lab.progress.v1";
  function getP() { try { return JSON.parse(localStorage.getItem(KEY)) || { passed: {} }; } catch (e) { return { passed: {} }; } }
  function save(p) { try { localStorage.setItem(KEY, JSON.stringify(p)); } catch (e) {} }
  function passed(id) { return !!getP().passed[id]; }
  function open(prev) { return !prev || passed(prev); }

  // Speech: turn TeX into words before KaTeX replaces it.
  var WORDS = [
    [/\\frac\{([^{}]*)\}\{([^{}]*)\}/g, " $1 over $2 "], [/\\sqrt\{([^{}]*)\}/g, " square root of $1 "],
    [/\\mathbb\{([A-Z])\}/g, " $1 "], [/\\mathcal\{([A-Z])\}/g, " script $1 "], [/\\operatorname\{([^{}]*)\}/g, " $1 "],
    [/\\text\{([^{}]*)\}/g, " $1 "], [/\\notin/g, " not in "], [/\\in\b/g, " in "], [/\\subseteq/g, " is a subset of "],
    [/\\subset/g, " is a subset of "], [/\\cup/g, " union "], [/\\cap/g, " intersect "], [/\\forall/g, " for all "],
    [/\\exists/g, " there exists "], [/\\mapsto/g, " maps to "], [/\\to\b/g, " to "], [/\\Rightarrow|\\implies/g, " implies "],
    [/\\iff|\\Leftrightarrow/g, " if and only if "], [/\\leq?\b/g, " is at most "], [/\\geq?\b/g, " is at least "],
    [/\\neq?\b/g, " is not equal to "], [/\\times/g, " times "], [/\\cdot/g, " times "], [/\\circ/g, " composed with "],
    [/\\sum/g, " sum "], [/\\prod/g, " product "], [/\\int/g, " integral "], [/\\oint/g, " contour integral "], [/\\infty/g, " infinity "],
    [/\\lim/g, " limit "], [/\\sup/g, " supremum "], [/\\inf\b/g, " infimum "], [/\\cong/g, " is isomorphic to "],
    [/\\langle/g, " angle "], [/\\rangle/g, " angle "], [/\\ker/g, " kernel "], [/\\det/g, " determinant "],
    [/\\varepsilon|\\epsilon/g, " epsilon "], [/\\emptyset|\\varnothing/g, " the empty set "], [/\\neg/g, " not "],
    [/\\wedge/g, " and "], [/\\vee/g, " or "], [/\\otimes/g, " tensor "], [/\\oplus/g, " direct sum "],
    [/</g, " less than "], [/>/g, " greater than "], [/=/g, " equals "], [/\^\{?-1\}?/g, " inverse "], [/\^\{?2\}?/g, " squared "],
    [/\^/g, " to the "], [/_/g, " sub "], [/\\([a-zA-Z]+)/g, " $1 "], [/[{}$\\]/g, " "], [/\|/g, " norm "]
  ];
  function speakable(text) {
    return text.replace(/\$\$?([^$]+)\$\$?/g, function (_, tex) {
      var s = tex; WORDS.forEach(function (w) { s = s.replace(w[0], w[1]); }); return " " + s + " ";
    }).replace(/\s+/g, " ");
  }

  document.addEventListener("DOMContentLoaded", function () {
    var body = document.body, lid = body.getAttribute("data-lesson");
    var speech = "";
    if (lid) {
      var parts = []; document.querySelectorAll(".speak").forEach(function (el) { parts.push(el.innerText || el.textContent); });
      speech = speakable(document.querySelector("h1").textContent + ". " + parts.join(" "));
    }
    if (window.renderMathInElement) {
      renderMathInElement(document.body, { delimiters: [
        { left: "$$", right: "$$", display: true }, { left: "$", right: "$", display: false }], throwOnError: false });
    }
    // Index status
    if (body.getAttribute("data-page") === "index") {
      document.querySelectorAll("li.unit[data-id]").forEach(function (li) {
        var id = li.getAttribute("data-id"), st = li.querySelector(".status");
        if (passed(id)) { li.classList.add("done"); st.textContent = "passed"; }
        else if (open(li.getAttribute("data-prev"))) { li.classList.add("open"); st.textContent = "open"; }
        else { li.classList.add("lockedu"); st.textContent = "locked"; var a = li.querySelector("a"); a.setAttribute("aria-disabled", "true"); }
      });
      var r = document.getElementById("reset");
      if (r) r.onclick = function () { if (confirm("Reset all progress in this browser?")) { localStorage.removeItem(KEY); location.reload(); } };
    }
    if (!lid) return;
    if (!open(body.getAttribute("data-prev"))) {
      document.getElementById("locked").hidden = false; document.getElementById("content").hidden = true;
    }
    // Listen
    var synth = null; var hasTTS = ("speechSynthesis" in window);
    var L = document.getElementById("listen"), P = document.getElementById("pause"), S = document.getElementById("stop");
    if (!hasTTS) { L.disabled = true; L.textContent = "Listen (not supported here)"; }
    else {
      L.onclick = function () {
        synth = synth || window.speechSynthesis;
        if (synth.paused) { synth.resume(); return; }
        synth.cancel();
        // Split into sentence chunks; long utterances get cut off in some browsers.
        speech.match(/[^.!?]+[.!?]*/g).forEach(function (c) { var u = new SpeechSynthesisUtterance(c.trim()); u.rate = 0.95; synth.speak(u); });
      };
      P.onclick = function () { if (synth) synth.pause(); };
      S.onclick = function () { if (synth) synth.cancel(); };
    }
    // Quiz
    var form = document.getElementById("quiz");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var ok = 0, total = 0, blank = 0;
      form.querySelectorAll("fieldset.qq").forEach(function (fs) {
        total++;
        var pick = fs.querySelector("input:checked"), why = fs.querySelector(".why");
        fs.classList.remove("right", "wrong");
        if (!pick) { blank++; return; }
        if (pick.value === fs.getAttribute("data-answer")) { ok++; fs.classList.add("right"); why.hidden = true; }
        else { fs.classList.add("wrong"); why.hidden = false; }
      });
      var need = +form.getAttribute("data-need"), res = document.getElementById("result");
      if (blank) { res.className = "res warn"; res.textContent = "Answer every question first (" + blank + " left)."; return; }
      if (ok >= need) {
        var p = getP(); p.passed[lid] = true; save(p);
        res.className = "res pass"; res.innerHTML = "Passed: " + ok + " of " + total + ". The next unit is open.";
      } else {
        res.className = "res fail"; res.textContent = ok + " of " + total + ". Read the notes under the missed questions, revisit that part of the lesson, then retake.";
      }
    });
  });
})();
