# Math 55 Lab

An independent, self-paced course modeled on the published syllabus of the Math 55 sequence
(55a: algebra and group theory; 55b: real and complex analysis). Not affiliated with, endorsed by,
or produced by Harvard University. All lessons are original.

## Open it

Open `index.html` in a browser (double-click it). No server, no network, no accounts: KaTeX is vendored
in `assets/katex/` and progress is stored only in the browser's localStorage.

## How each unit works

1. **Learn**: definitions, theorems, full proofs, worked examples. A **Listen** button reads it aloud (Web Speech API).
2. **Your turn**: guided problems with hidden step-by-step solutions.
3. **Problem set**: proof-style problems with hints and full solutions behind toggles.
4. **Skill check**: questions that mirror the lesson. Passing (80%) opens the next unit. No points or rewards.
5. **Review sheet**: `review/<unit>.html`, a 1–2 page printable summary of exactly that lesson.

## Build and check

```
python3 build.py              # content/*.py -> index.html, lessons/, review/
python3 tools/check_site.py   # local links, lesson structure, KaTeX render check in headless Chrome
```

Lesson sources live in `content/<id>.py` (a1–a7 for 55a, b1–b6 for 55b). See SOURCES.md.
