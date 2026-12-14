#!/usr/bin/env python3
"""Builds the static site from content/*.py into the repo root (index.html, lessons/, review/)."""
import importlib.util, os, re, html, json

ROOT = os.path.dirname(os.path.abspath(__file__))

PLAN = [
  ("a1", "55a", "Sets, Logic, and Proof Writing"),
  ("a2", "55a", "Groups, Rings, and Fields"),
  ("a3", "55a", "Vector Spaces and Linear Maps"),
  ("a4", "55a", "Eigenvalues and Spectral Theory"),
  ("a5", "55a", "Inner Product Spaces"),
  ("a6", "55a", "Multilinear Algebra and Determinants"),
  ("a7", "55a", "Group Actions and an Introduction to Representations"),
  ("b1", "55b", "The Real Numbers and Metric Spaces"),
  ("b2", "55b", "Topology: Compactness and Connectedness"),
  ("b3", "55b", "Sequences and Series"),
  ("b4", "55b", "Continuity, Differentiation, and Riemann Integration"),
  ("b5", "55b", "Uniform Convergence"),
  ("b6", "55b", "Complex Analysis: Holomorphic Functions, Cauchy, Residues"),
]
ORDER = [p[0] for p in PLAN]
COURSE_NAME = {"55a": "55a &middot; Studies in Algebra and Group Theory (modeled)",
               "55b": "55b &middot; Studies in Real and Complex Analysis (modeled)"}
DISCLAIMER = ("An independent, self-paced course modeled on the published Math 55 syllabus. "
              "Not affiliated with, endorsed by, or produced by Harvard University.")
KIND_LABEL = {"def": "Definition", "thm": "Theorem", "lem": "Lemma", "cor": "Corollary",
              "prop": "Proposition", "ex": "Worked example", "proof": "Proof", "note": "Remark",
              "p": None}

def load(lid):
    path = os.path.join(ROOT, "content", lid + ".py")
    if not os.path.exists(path):
        return None
    spec = importlib.util.spec_from_file_location("c_" + lid, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.L

def mathsafe(s):
    """Escape <, >, & inside $...$ so HTML parsing never eats math."""
    def fix(m):
        t = m.group(0)
        return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"\$\$.+?\$\$|\$[^$]+?\$", fix, s, flags=re.S)

def page(title, body, depth, extra_body_attrs="", scripts=True):
    up = "../" * depth
    js = (f'<script defer src="{up}assets/katex/katex.min.js"></script>'
          f'<script defer src="{up}assets/katex/auto-render.min.js"></script>'
          f'<script defer src="{up}assets/app.js"></script>') if scripts else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="{up}assets/katex/katex.min.css">
<link rel="stylesheet" href="{up}assets/style.css">
{js}
</head><body {extra_body_attrs}>
<header class="top"><a class="brand" href="{up}index.html">Math 55 Lab</a>
<span class="tag">independent course modeled on the Math 55 syllabus</span></header>
<main>
{body}
</main>
<footer class="foot"><p>{DISCLAIMER}</p></footer>
</body></html>
"""

def box(kind, title, content):
    label = KIND_LABEL.get(kind)
    head = ""
    if label:
        head = f'<h4>{label}{(" &mdash; " + title) if title else ""}</h4>'
    elif title:
        head = f"<h4>{title}</h4>"
    return f'<div class="box {kind}">{head}{mathsafe(content)}</div>'

def lesson_html(L, idx):
    lid = L["id"]
    prev = ORDER[idx - 1] if idx > 0 else ""
    nxt = ORDER[idx + 1] if idx + 1 < len(ORDER) else ""
    num = idx + 1
    parts = []
    parts.append(f"""<div class="crumbs"><a href="../index.html">All units</a> &rsaquo; {COURSE_NAME[L['course']]}</div>
<h1><span class="unum">Unit {num}</span> {L['title']}</h1>
<p class="lede">{mathsafe(L['summary'])}</p>
<div class="toolbar">
<button class="btn" id="listen" type="button">&#9654; Listen</button>
<button class="btn ghost" id="pause" type="button">Pause</button>
<button class="btn ghost" id="stop" type="button">Stop</button>
<a class="btn ghost" href="../review/{lid}.html">Printable review sheet</a>
</div>
<nav class="toc"><a href="#teach">1 &middot; Learn</a><a href="#yourturn">2 &middot; Your turn</a><a href="#pset">3 &middot; Problem set</a><a href="#check">4 &middot; Skill check</a></nav>
<div id="locked" class="locked" hidden><h2>Locked</h2><p>This unit opens after you pass the skill check in
<a href="{prev or lid}.html">the previous unit</a>. Mastery first: each unit builds directly on the last.</p></div>
<div id="content">""")
    parts.append('<section id="teach" class="speak"><h2>1 &middot; Learn</h2>')
    for item in L["teach"]:
        kind, title, content = item
        parts.append(box(kind, title, content))
    parts.append("</section>")
    parts.append('<section id="yourturn"><h2>2 &middot; Your turn</h2><p class="muted">Try each one on paper before opening the steps.</p>')
    for i, (q, steps) in enumerate(L["yourturn"], 1):
        lis = "".join(f"<li>{mathsafe(s)}</li>" for s in steps)
        parts.append(f'<div class="prob"><p class="q speak"><b>Your turn {i}.</b> {mathsafe(q)}</p>'
                     f'<details><summary>Show step-by-step solution</summary><ol class="steps">{lis}</ol></details></div>')
    parts.append("</section>")
    parts.append('<section id="pset"><h2>3 &middot; Problem set</h2><p class="muted">Proof-style problems in the spirit of a hard weekly set. Write full proofs; use the hint only after a real attempt.</p>')
    for i, (q, hint, sol) in enumerate(L["pset"], 1):
        parts.append(f'<div class="prob"><p class="q"><b>Problem {i}.</b> {mathsafe(q)}</p>'
                     f'<details><summary>Hint</summary><div class="hint">{mathsafe(hint)}</div></details>'
                     f'<details><summary>Full solution</summary><div class="sol">{mathsafe(sol)}</div></details></div>')
    parts.append("</section>")
    need = L.get("pass", max(1, -(-len(L["check"]) * 4 // 5)))
    parts.append(f'<section id="check"><h2>4 &middot; Skill check</h2><p class="muted">Every question tests something taught above. Pass mark: {need} of {len(L["check"])}. Passing unlocks the next unit. Retake as often as you like.</p>'
                 f'<form id="quiz" data-need="{need}">')
    for i, (q, choices, ans, why) in enumerate(L["check"], 1):
        opts = "".join(f'<label class="opt"><input type="radio" name="q{i}" value="{j}"> <span>{mathsafe(c)}</span></label>'
                       for j, c in enumerate(choices))
        parts.append(f'<fieldset class="qq" data-answer="{ans}"><legend><b>{i}.</b> {mathsafe(q)}</legend>{opts}'
                     f'<div class="why" hidden>{mathsafe(why)}</div></fieldset>')
    parts.append('<button class="btn" type="submit">Check my answers</button><div id="result" aria-live="polite"></div></form></section>')
    nav = '<nav class="pn">'
    nav += f'<a href="{prev}.html">&larr; Previous unit</a>' if prev and load(prev) else "<span></span>"
    nav += f'<a href="{nxt}.html">Next unit &rarr;</a>' if nxt and load(nxt) else "<span></span>"
    nav += "</nav>"
    parts.append("</div>" + nav)
    attrs = f'data-lesson="{lid}" data-prev="{prev}"'
    return page(f"Unit {num}: {L['title']} | Math 55 Lab", "\n".join(parts), 1, attrs)

def review_html(L, idx):
    num = idx + 1
    out = [f'<div class="sheet"><div class="noprint crumbs"><a href="../lessons/{L["id"]}.html">&larr; Back to the lesson</a> &middot; <button class="btn ghost" type="button" onclick="window.print()">Print</button></div>',
           f'<h1 class="sheet-h">Review sheet &middot; Unit {num}: {L["title"]}</h1>',
           '<h3>Definitions and results</h3><ul class="rv">']
    for kind, title, content in L["teach"]:
        if kind in ("def", "thm", "lem", "cor", "prop"):
            out.append(f'<li><b>{KIND_LABEL[kind]}{(" (" + title + ")") if title else ""}.</b> {mathsafe(content)}</li>')
    out.append("</ul>")
    out.append('<h3>Key moves from the worked examples</h3><ul class="rv">')
    out += [f"<li>{mathsafe(k)}</li>" for k in L["keys"]]
    out.append("</ul><h3>Practice from the lesson</h3><ol class=\"rv\">")
    out += [f"<li>{mathsafe(q)}</li>" for q, _ in L["yourturn"]]
    out.append("</ol><h3>Self-check</h3><ul class=\"rv\">")
    out += [f"<li>{mathsafe(q)}</li>" for q, *_ in L["check"]]
    out.append("</ul></div>")
    return page(f"Review: Unit {num} | Math 55 Lab", "\n".join(out), 1, 'class="review"')

def index_html(loaded):
    rows = []
    for course in ("55a", "55b"):
        rows.append(f'<h2>{COURSE_NAME[course]}</h2><ol class="units">')
        for idx, (lid, c, title) in enumerate(PLAN):
            if c != course: continue
            prev = ORDER[idx - 1] if idx > 0 else ""
            if lid in loaded:
                rows.append(f'<li class="unit" data-id="{lid}" data-prev="{prev}"><a href="lessons/{lid}.html"><span class="unum">Unit {idx+1}</span> {title}</a>'
                            f'<span class="status"></span> <a class="small" href="review/{lid}.html">review sheet</a></li>')
            else:
                rows.append(f'<li class="unit soon"><span class="unum">Unit {idx+1}</span> {title} <span class="status">in progress</span></li>')
        rows.append("</ol>")
    body = f"""<h1>Math 55 Lab</h1>
<p class="lede">A rigorous, self-paced course in two halves, modeled on the topics of the Math 55 sequence:
abstract and linear algebra (55a), then real and complex analysis (55b). Each unit teaches first, then gives
guided problems, a proof-heavy problem set, a skill check, and a printable review sheet.</p>
<div class="howto"><b>How it works.</b> Units open in order. Pass a unit's skill check to open the next one.
Progress is saved only in this browser (localStorage). There are no points or rewards; the goal is mastery.
<button class="btn ghost" id="reset" type="button">Reset progress</button></div>
{''.join(rows)}
<h2>Reading list (the standard texts this course follows)</h2>
<ul><li>Axler, <i>Linear Algebra Done Right</i></li><li>Artin, <i>Algebra</i></li><li>Rudin, <i>Principles of Mathematical Analysis</i></li>
<li>Munkres, <i>Topology</i></li><li>Ahlfors, <i>Complex Analysis</i>; Stein &amp; Shakarchi, <i>Complex Analysis</i></li></ul>
<p class="muted">All lessons here are original. These books are recommended companions, not reproduced.</p>"""
    return page("Math 55 Lab", body, 0, 'data-page="index"')

def main():
    loaded = {}
    for lid in ORDER:
        L = load(lid)
        if L: loaded[lid] = L
    os.makedirs(os.path.join(ROOT, "lessons"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "review"), exist_ok=True)
    for idx, lid in enumerate(ORDER):
        if lid not in loaded: continue
        L = loaded[lid]
        for key in ("teach", "yourturn", "pset", "check", "keys"):
            assert L.get(key), f"{lid} missing {key}"
        with open(os.path.join(ROOT, "lessons", lid + ".html"), "w") as f: f.write(lesson_html(L, idx))
        with open(os.path.join(ROOT, "review", lid + ".html"), "w") as f: f.write(review_html(L, idx))
    with open(os.path.join(ROOT, "index.html"), "w") as f: f.write(index_html(loaded))
    print("built", len(loaded), "units:", ", ".join(loaded))

if __name__ == "__main__":
    main()
