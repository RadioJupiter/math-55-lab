#!/usr/bin/env python3
"""Site checks: local links/assets exist, lesson structure, and KaTeX renders with zero errors (headless Chrome)."""
import os, re, sys, subprocess, glob, html, tempfile, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get("CHROME", "google-chrome")
pages = [os.path.join(ROOT, "index.html")] + sorted(glob.glob(os.path.join(ROOT, "lessons", "*.html"))) + sorted(glob.glob(os.path.join(ROOT, "review", "*.html")))
bad = []
for p in pages:
    src = open(p).read()
    for ref in re.findall(r'(?:href|src)="([^"]+)"', src):
        if ref.startswith(("http:", "https:", "mailto:", "#", "javascript:")): continue
        target = os.path.normpath(os.path.join(os.path.dirname(p), ref.split("#")[0]))
        if not os.path.exists(target): bad.append(f"{os.path.relpath(p, ROOT)}: broken link {ref}")
    if re.search(r'https?://(?!www\.w3\.org)', src): bad.append(f"{os.path.relpath(p, ROOT)}: external URL (site must be fully local)")
    if "/lessons/" in p:
        for sec in ("teach", "yourturn", "pset", "check"):
            if f'id="{sec}"' not in src: bad.append(f"{p}: missing section {sec}")
        if 'id="listen"' not in src: bad.append(f"{p}: no Listen button")
for p in pages:
    dom = ""
    for attempt in range(4):
        prof = tempfile.mkdtemp(prefix="m55chk")
        try:
            dom = subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", 
                                  "--virtual-time-budget=8000", "--dump-dom", "file://" + p], capture_output=True, text=True, timeout=90).stdout
        except subprocess.TimeoutExpired:
            dom = ""
        shutil.rmtree(prof, ignore_errors=True)
        if "</body>" in dom: break
    if "</body>" not in dom:
        bad.append(f"{p}: chrome returned no DOM"); continue
    rel = os.path.relpath(p, ROOT)
    nerr = dom.count("katex-error"); nk = len(re.findall(r'class="katex"', dom))
    stripped = re.sub(r"<(script|annotation|style)[^>]*>.*?</\1>", "", dom, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", " ", stripped))
    dollars = text.count("$")
    if nerr: bad.append(f"{rel}: {nerr} KaTeX errors: " + "; ".join(re.findall(r'katex-error"[^>]*title="([^"]{0,120})', dom)[:3]))
    if dollars: bad.append(f"{rel}: {dollars} unrendered '$' left")
    if rel != "index.html" and nk == 0: bad.append(f"{rel}: no rendered math")
    print(f"{rel}: {nk} formulas, {nerr} errors, {dollars} stray $")
print("\n".join(bad) if bad else "ALL CHECKS PASSED")
sys.exit(1 if bad else 0)
