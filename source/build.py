#!/usr/bin/env python3
"""Build everything from the week modules: workbook.json, the website in dist/, CSV data, and the docs.

Run from anywhere:  python3 source/build.py   (then source/build_pdfs.py for the PDFs)
"""
import csv, html, json, re, sys, hashlib, shutil
from pathlib import Path
from importlib import import_module

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(HERE / "content"))
from sources import SOURCES, ACCESSED  # noqa: E402
from common import numbered  # noqa: E402

TITLE = "Around the World in Several Variables"
COURSE = "Math 22 / Application Worksheets"
DESIGNER = '<a href="https://abhinav_jha.codeberg.page/">Abhinav Jha</a>'
DESC = f"{TITLE}: UCSC Math 22 application worksheets with real data from around the world, answer checks, hints, and worked solutions."
WEEKS = [import_module(f"week_{n:02d}").WEEK for n in range(2, 11)]

# ----------------------------------------------------------------- content model
def workbook():
    weeks = []
    for w in WEEKS:
        n = w["week"]; probs = []
        for i, p in enumerate(w["problems"], 1):
            probs.append(numbered(p, f"w{n:02d}-p{i}"))
        weeks.append({k: w[k] for k in ("week", "title", "subtitle", "overview", "skills", "formulas", "theory", "sources")} | {"problems": probs})
    used = {k for w in weeks for p in w["problems"] for k in p["sources"]} | {k for w in weeks for k in w["sources"]}
    assert used == set(SOURCES), ("unused or missing sources", used ^ set(SOURCES))
    return {"title": TITLE, "course": COURSE, "version": 1, "accessed": ACCESSED,
            "sources": SOURCES, "weeks": weeks}

def slim(data):
    return {"weeks": [{"week": w["week"], "problems": [{"id": p["id"], "questions": [
        {k: v for k, v in q.items() if k != "prompt"} for q in p["questions"]]} for p in w["problems"]]} for w in data["weeks"]]}

# ----------------------------------------------------------------- text helpers
def esc(s):
    return html.escape(s, quote=False)

def _visible(m):
    return len(re.sub(r"\\[a-zA-Z]+|[{}]", "", m))

def _split_top(m, seps):
    """Split a TeX string before top-level separators (outside braces and \\left...\\right)."""
    pieces, depth, cur, i = [], 0, "", 0
    while i < len(m):
        if m.startswith("\\left", i): depth += 1
        if m.startswith("\\right", i): depth -= 1
        c = m[i]
        if c == "{": depth += 1
        if c == "}": depth -= 1
        hit = next((sep for sep in seps if depth == 0 and m.startswith(sep, i) and cur and cur[-1] not in "({[^_" and not cur.endswith("\\")), None)
        if hit and not (sep_is_letter := hit[0] == "\\" and i + len(hit) < len(m) and m[i + len(hit)].isalpha()):
            pieces.append(cur); cur = ""
        cur += c; i += 1
    pieces.append(cur)
    return [p for p in pieces if p]

def math_chunks(m, limit=48):
    """Long inline formulas are split at relations (then at + and -) so that phones can wrap them."""
    if _visible(m) <= limit or "\\begin" in m:
        return [m]
    out = []
    for chunk in _split_top(m, ["=", "\\approx", "\\le", "\\ge"]):
        out.extend(_split_top(chunk, ["+", "-"]) if _visible(chunk) > limit else [chunk])
    # re-join tiny neighbours so that each piece is a reasonable size
    merged = []
    for c in out:
        if merged and _visible(merged[-1]) + _visible(c) <= limit:
            merged[-1] += c
        else:
            merged.append(c)
    return merged

def rich(s):
    """Escape text and wrap $...$ math for MathJax; long formulas become several wrap-friendly pieces."""
    parts = re.split(r"(\$[^$]+\$)", s)
    out = []
    for part in parts:
        if part.startswith("$") and part.endswith("$") and len(part) > 1:
            out.append("<wbr>".join('<span class="math-inline">\\(' + esc(c) + "\\)</span>" for c in math_chunks(part[1:-1])))
        else:
            out.append(re.sub(r"\*([^*]+)\*", r"<em>\1</em>", esc(part)))  # *term*: a term of the field, where it is explained
    return "".join(out)

def attr(s):
    return html.escape(s, quote=True)

def numeric(expr):
    from sympy import sympify, N, pi, sqrt, exp, log, sin, cos, tan, asin, acos, atan
    return float(N(sympify(str(expr).replace("^", "**"), locals={"log": log, "pi": pi, "sqrt": sqrt, "exp": exp,
             "sin": sin, "cos": cos, "tan": tan, "asin": asin, "acos": acos, "atan": atan}), 15))

def fmt(v):
    a = abs(v)
    if a == 0: return "0"
    if a >= 1000: s = f"{v:,.1f}" if a < 1e5 else f"{v:,.0f}"
    elif a >= 1: s = f"{v:.4g}" if a < 100 else f"{v:.2f}"
    else: s = f"{v:.3g}"
    s = s.rstrip("0").rstrip(".") if "." in s and "e" not in s else s
    return s.replace("-", "−")

def final_answer(q):
    if q["kind"] == "choice":
        return rich(q["options"][int(q["expected"])])
    if q["kind"] == "vector":
        return "⟨" + ", ".join(fmt(numeric(e)) for e in q["expected"]) + "⟩" + (" " + esc(q["units"]) if q["units"] else "")
    v = numeric(q["expected"])
    return ("≈ " if abs(v - round(v, 4)) > 1e-9 else "") + fmt(v) + (" " + esc(q["units"]) if q["units"] else "")

# ----------------------------------------------------------------- page chrome
def version():
    h = hashlib.sha1()
    for f in sorted((DIST / "assets").glob("*.*")):
        if f.is_file(): h.update(f.read_bytes())
    for sub in ("figures", "photos"):
        for f in sorted((DIST / "assets" / sub).glob("*")):
            if f.is_file(): h.update(f.read_bytes())
    h.update(json.dumps(slim(DATA)).encode())
    return h.hexdigest()[:10]

def head(title):
    v = VER
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<meta name="referrer" content="strict-origin-when-cross-origin"><meta name="description" content="{attr(DESC)}">'
            f'<title>{esc(title)}</title><link rel="icon" href="assets/favicon.svg" type="image/svg+xml">'
            f'<link rel="stylesheet" href="assets/style.css?v={v}"><script src="assets/layout.js?v={v}"></script>'
            f'<script src="assets/workbook.js?v={v}" defer></script><script src="assets/checker.js?v={v}" defer></script>'
            f'<script src="assets/app.js?v={v}" defer></script><script src="assets/vendor/mathlive/mathlive.min.js?v={v}" defer></script>'
            f'<script src="assets/mathfield.js?v={v}" defer></script><script src="assets/mathjax-config.js?v={v}" defer></script>'
            f'<script src="assets/vendor/mathjax/startup.js?v={v}" defer></script></head><body><a class="skip-link" href="#main">Skip to content</a>'
            f'<header class="site-header"><a class="brand" href="index.html"><span class="brand-mark" aria-hidden="true">∂</span>'
            f'<span>{TITLE}<small>{COURSE}</small></span></a><nav aria-label="Main navigation"><a href="index.html">All weeks</a>'
            f'<a href="sources.html">Data &amp; sources</a><a href="acknowledgements.html">Acknowledgements</a></nav></header>')

FOOT = (f'<footer class="site-footer"><p>Practice with a place in mind.</p><span>Designed by {DESIGNER} · <a href="LICENSE.txt">MIT License</a> · '
        f'<a href="acknowledgements.html">Acknowledgements</a> · Math 22 independent course companion · No sign-in required</span>'
        f'<a href="sources.html">Data and sources</a></footer><div class="toast" role="status" aria-live="polite"></div></body></html>')

# ----------------------------------------------------------------- source cards
def source_card(key, tag="article"):
    s = SOURCES[key]
    rows = "".join("<tr>" + "".join(f"<td>{rich(c)}</td>" for c in r) + "</tr>" for r in s["rows"])
    return (f'<{tag} class="source-card" id="source-{key}"><span class="eyebrow">{esc(s["kind"])}</span><h3>{esc(s["title"])}</h3>'
            f'<p>{rich(s["note"])}</p><div class="table-wrap"><table><thead><tr>' + "".join(f'<th scope="col">{esc(h)}</th>' for h in s["headers"]) +
            f'</tr></thead><tbody>{rows}</tbody></table></div><a class="text-link" href="{attr(s["url"])}" target="_blank" rel="noopener">Read the primary source ↗</a> '
            f'<a class="text-link" href="downloads/data/{key}.csv" download>Download CSV ↓</a></{tag}>')

# ----------------------------------------------------------------- week page
ANSWER_HELP = ('<details class="answer-help"><summary>Entering answers</summary><ul class="format-list">'
    '<li>Type numbers or formulas: fractions, decimals, pi, e, sqrt(...), sin(...), cos(...), exp(...), log(...) (natural log). Use ^ for powers and radians inside trig functions; separate vector components with commas.</li>'
    '<li>Any equivalent form is accepted: 3/2, 1.5, and 6/4 are all the same answer.</li>'
    '<li>Decimals must be correct to two decimal places (answers smaller than 0.1 need two significant digits), unless the answer box names another precision, such as the nearest whole number for large answers. Exact forms such as 46656/pi are always fine.</li>'
    '<li>LaTeX such as \\frac{1}{2}, \\sqrt{2}, and \\pi also works. Units are shown beside each box; leave them out of your answer.</li></ul>'
    '<p>Hints and solutions are built into the page, and nothing you type is sent anywhere: your answers and notes stay in this browser. This is an ungraded practice site.</p></details>')

STEP_ANSWER_HELP = ('<details class="answer-help"><summary>Entering answers</summary><ul class="format-list">'
    '<li>Type numbers or formulas, such as 3/2, 1.5, sqrt(2), or (5 - 2c)/3. Leave out units.</li>'
    '<li>Round decimals to two places, unless the box says otherwise.</li>'
    '<li>Any correct form of a formula is accepted. Use the letters of the problem, and write a square root as sqrt(x) and a power as x^2.</li></ul>'
    '<p>Your answers stay in this browser.</p></details>')

PRECISION = {4: "to four decimal places", 3: "to three decimal places", 2: "to two decimal places", 1: "to one decimal place", 0: "to the nearest whole number", -1: "to the nearest 10", -2: "to the nearest 100"}

def cell_html(label, **attrs):
    extra = "".join(f' {k}="{attr(v)}"' for k, v in attrs.items())
    return f'<input type="text" data-cell aria-label="{attr(label)}" autocomplete="off" autocapitalize="off" spellcheck="false"{extra}>'

def matrix_html(q):
    cols, rows, bar = q["cols"], q["rows"], q["bar"]
    line = lambda j: ' class="after-bar"' if bar is not None and j == bar else ""
    head = ""
    if cols:
        head = "<thead><tr>" + ("<td></td>" if rows else "") + "".join(f'<th scope="col"{line(j)}>{rich(c)}</th>' for j, c in enumerate(cols)) + "</tr></thead>"
    body = ""
    for i, row in enumerate(q["expected"]):
        name = rows[i] if rows else f"Row {i + 1}"
        body += "<tr>" + (f'<th scope="row">{rich(name)}</th>' if rows else "")
        body += "".join(f"<td{line(j)}>" + cell_html(f"{name}, column {j + 1}") + "</td>" for j in range(len(row))) + "</tr>"
    return f'<div class="matrix-wrap"><table class="matrix-entry">{head}<tbody>{body}</tbody></table></div>'  + (f'<p class="entry-note">{esc(q["note"])}</p>' if q["note"] else "")

def fields_html(q):
    out = ""
    for f in q["fields"]:
        note = PRECISION[f["decimals"]] if "decimals" in f and numeric(f["expected"]) != round(numeric(f["expected"]), f["decimals"]) else ""
        out += (f'<label class="field{" field-formula" if "at" in f else ""}"><span class="field-lead">{rich(f["lead"])}</span>' + cell_html(f["name"])
                + (f'<span class="answer-unit">{esc(f["units"])}</span>' if f["units"] else "") + (f'<small>{note}</small>' if note else "") + "</label>")
    return f'<div class="field-list">{out}</div>'

def question_html(q):
    qid = q["id"]
    part = f'<span class="part-label">{q["label"]}</span>' if q["label"] else ""
    name = f'part {q["label"]}' if q["label"] else "this step"
    h = f'<section class="question" data-question="{qid}"><h4>{part}{rich(q["prompt"])}</h4><form data-answer-form="{qid}">'
    if q["kind"] == "choice":
        h += f'<fieldset class="choices"><legend class="sr-only">Choose an answer for {name}</legend>'
        h += "".join(f'<label><input type="radio" name="{qid}" value="{i}"><span>{rich(o)}</span></label>' for i, o in enumerate(q["options"]))
        h += "</fieldset>"
    elif q["kind"] == "matrix":
        h += matrix_html(q)
    elif q["kind"] == "fields":
        h += fields_html(q)
    else:
        ph = "Comma-separated expressions" if q["kind"] == "vector" else "e.g. 3/2, pi/4, sqrt(2)"
        if "decimals" in q:
            ph += " · checked " + PRECISION[q["decimals"]]
        unit = f'<span class="answer-unit">{esc(q["units"])}</span>' if q["units"] else ""
        h += (f'<label class="sr-only" for="answer-{qid}">Final answer for {name}</label><div class="answer-input-wrap">'
              f'<input id="answer-{qid}" name="{qid}" type="text" autocomplete="off" spellcheck="false" placeholder="{ph}" aria-describedby="format-{qid} feedback-{qid}">{unit}</div>'
              f'<span class="format-note" id="format-{qid}">{ph}</span>')
    h += (f'<div class="answer-actions"><button class="button check-button" type="submit">Check answer</button>'
          f'<button class="hint-button" type="button" data-hint="{qid}" aria-controls="hints-{qid}" aria-expanded="false">Need a hint?</button></div>'
          f'<p class="feedback" id="feedback-{qid}" role="status" aria-live="polite"></p></form>'
          f'<div class="hint-panel" id="hints-{qid}" hidden><p class="hint-label">A step in the right direction</p><ol data-hints-list="{qid}"></ol></div></section>')
    return h

def photo_html(p):
    ph = p["photo"]
    lic = (f'<a href="{attr(ph["licenseUrl"])}">{esc(ph["license"])}</a>' if ph["licenseUrl"] else esc(ph["license"]))
    return (f'<figure class="problem-photo"><img src="assets/photos/{attr(ph["file"])}?v={VER}" alt="{attr(ph["alt"])}" loading="lazy">'
            f'<figcaption>Photo: {esc(ph["credit"])} · {lic} · <a href="{attr(ph["page"])}">Wikimedia Commons</a></figcaption></figure>')

def figure_html(p):
    f = p["figure"]
    return (f'<figure class="model-figure"><img src="assets/figures/{f["file"]}.svg?v={VER}" alt="{attr(f["alt"])}" loading="lazy">'
            f'<figcaption>{rich(f["caption"])}</figcaption></figure>')

def data_name(p):
    """What the values at the top are called: "published values", unless the problem says otherwise (invented measurements are not published)."""
    return p.get("data_name", "published values")

def with_link(html_text, pid, name):
    """[[data]] in a step becomes a link to the published values, which are stated once at the top of the problem."""
    return html_text.replace("[[data]]", f'<a href="#{pid}-data">{name}</a>')

def step_text(p, s):
    """The idea in the field, then in the algebra. The labels appear only where there are two sides to tell apart."""
    if not s["algebra"]:
        return f'<p class="step-text">{rich(s["scene"])}</p>'
    return "".join(f'<p class="step-text"><strong class="view">{esc(v)}.</strong> {rich(t)}</p>' for v, t in zip(p["views"], (s["scene"], s["algebra"])))

def step_html(p, s, i):
    """Paragraph, then its own check, then the same step worked out."""
    checks = {q["id"]: q for q in p["questions"]}
    h = (f'<section class="step" id="{s["id"]}" aria-labelledby="{s["id"]}-title"><h3 class="step-title" id="{s["id"]}-title"><span class="step-number">Step {i}</span>{esc(s["title"])}</h3>'
         + step_text(p, s) + "".join(question_html(checks[c]) for c in s["checks"]))
    h += (f'<details class="step-worked" data-solution="{s["id"]}"><summary>See this step worked out</summary><div>'
          + "".join(f"<p>{rich(w)}</p>" for w in s["worked"]) + "</div></details>")
    if s["picture"]:
        h += f'<details class="step-worked step-picture" data-picture="{s["id"]}"><summary>Compare your work with the picture</summary>{figure_html(p)}</details>'
    return with_link(h, p["id"], data_name(p)) + "</section>"

def problem_head(p, i):
    return (f'<article class="problem-card" id="{p["id"]}"><div class="problem-heading"><span class="eyebrow">Problem {i:02d} · {esc(p["region"])}</span>'
            f'<span class="tag ">Core</span></div><h2>{esc(p["title"])}</h2><p class="eyebrow place-line">{esc(p["place"])}</p>'
            f'{photo_html(p)}<div class="problem-context">{rich(p["context"])}</div>')

def problem_steps_html(p, i):
    """A problem as one line of reasoning: context, data and assumptions, then the steps in order."""
    ms = p["modelSpec"]
    src_links = " · ".join(f'<a href="#source-{k}">{esc(SOURCES[k]["title"])}</a>' for k in p["sources"])
    lis = lambda xs: "".join(f"<li>{rich(x)}</li>" for x in xs)
    return (problem_head(p, i)
         + f'<section class="model-panel" aria-label="What we start from"><h3 class="model-title">What we start from</h3><div class="model-grid">'
         f'<div class="model-step model-data" id="{p["id"]}-data"><h4>{esc(data_name(p).capitalize())}</h4><ul>{lis(ms["data"])}</ul><p class="source-links">Source: {src_links}</p></div>'
         f'<div class="model-step model-assume"><h4>Assumptions</h4><ul>{lis(ms["assume"])}</ul></div></div></section>'
         + "".join(step_html(p, s, j) for j, s in enumerate(p["steps"], 1))
         + f'<section class="closing"><h3>What you have found</h3><p>{rich(p["closing"])}</p></section></article>')

def problem_html(p, i):
    if "steps" in p:
        return problem_steps_html(p, i)
    ms = p["modelSpec"]
    src_links = " · ".join(f'<a href="#source-{k}">{esc(SOURCES[k]["title"])}</a>' for k in p["sources"])
    lis = lambda xs: "".join(f"<li>{rich(x)}</li>" for x in xs)
    h = (problem_head(p, i) +
         f'<section class="model-panel" aria-label="Building the model"><h3 class="model-title">Building the model</h3><div class="model-grid">'
         f'<div class="model-step model-data"><h4><span aria-hidden="true">1</span>From the real world</h4><ul>{lis(ms["data"])}</ul><p class="source-links">Source: {src_links}</p></div>'
         f'<div class="model-step model-assume"><h4><span aria-hidden="true">2</span>We assume</h4><ul>{lis(ms["assume"])}</ul></div>'
         f'<div class="model-step model-math"><h4><span aria-hidden="true">3</span>So the model is</h4><ul>{lis(ms["model"])}</ul></div></div>'
         f'{figure_html(p)}</section>'
         f'<div class="paper-prompt"><span class="eyebrow">First, on paper</span><p class="paper-note">With your group, on paper or a shared whiteboard, work down this list before typing any answers. '
         f'Items marked “Before (b)” set up that part; “After (c)” items check it.</p><ol class="work-steps">{lis(p["work"])}</ol></div>')
    h += "".join(question_html(q) for q in p["questions"])
    finals = "".join(f'<li><strong>{q["label"]}.</strong> {final_answer(q)}</li>' for q in p["questions"])
    h += (f'<details class="full-solution" data-solution="{p["id"]}"><summary>View full solution <span aria-hidden="true">+</span></summary><div class="solution-body">'
          f'<p class="eyebrow">Follow the reasoning</p><ol class="solution-steps">{lis(p["solution"])}</ol>'
          f'<div class="result-box"><h3>Final answers</h3><ul>{finals}</ul></div>'
          f'<div class="discussion-answer"><h3>Discussion</h3><p>{rich(p["discussionSolution"])}</p></div></div></details>'
          f'<div class="reflection"><strong>Think it through</strong><p>{rich(p["reflection"])}</p><label class="sr-only" for="reflection-{p["id"]}">Your reflection</label>'
          f'<textarea id="reflection-{p["id"]}" data-reflection="{p["id"]}" rows="2" placeholder="Optional notes for your discussion…"></textarea>'
          f'<small>Saved on this browser · Discussion prompt, not automatically graded</small></div></article>')
    return h

def week_page(w, prev_n, next_n):
    n = w["week"]; nq = sum(len(p["questions"]) for p in w["problems"])
    steps = any("steps" in p for p in w["problems"])
    side_note = ("<strong>One step at a time.</strong><p>Work it on paper, check it, then go on.</p>" if steps else
                 "<strong>Work on paper first.</strong><p>Answer checks verify final expressions, not the reasoning that earns full credit.</p>")
    answer_help = STEP_ANSWER_HELP if steps else ANSWER_HELP
    side = "".join(f'<a href="week-{x["week"]:02d}.html" {"aria-current=\"page\"" if x["week"] == n else ""}><span>{x["week"]:02d}</span>{esc(x["title"])}</a>' for x in DATA["weeks"])
    theory = ('<h2 class="ref-heading">Read the theory</h2><p><a href="https://openstax.org/details/books/calculus-volume-3">OpenStax <cite>Calculus Volume 3</cite></a> '
              '(free, CC BY-NC-SA) · also <a href="https://scholarworks.gvsu.edu/books/19/"><cite>Active Calculus Multivariable</cite></a></p><ul>'
              + "".join(f'<li><a href="{attr(u)}">{esc(t)}</a></li>' for t, u in w["theory"]) + "</ul>")
    h = head(f"Week {n} · {w['title']} · {TITLE}")
    h += (f'<div class="learning-layout"><aside class="week-sidebar" id="week-sidebar"><button class="sidebar-toggle" type="button" data-sidebar-toggle aria-controls="week-sidebar" aria-expanded="true"><span aria-hidden="true">«</span> Hide weeks</button>'
          f'<a class="back-link" href="index.html">← The collection</a><p class="eyebrow">Your field guide</p><nav aria-label="Weeks">{side}</nav>'
          f'<div class="sidebar-note">{side_note}</div></aside>'
          f'<main id="main" class="week-main" data-current-week="{n}"><button class="sidebar-reopen" type="button" data-sidebar-toggle aria-controls="week-sidebar" aria-expanded="false"><span aria-hidden="true">☰</span> Show weeks</button>'
          f'<section class="week-intro"><p class="eyebrow">Application Worksheets / Week {n:02d}</p><h1>{esc(w["title"])}</h1><p class="week-subtitle">{esc(w["subtitle"])}</p>'
          f'<div class="week-tools"><a class="button primary" href="downloads/application_worksheet_week_{n:02d}.pdf" download>Worksheet PDF ↓</a>'
          f'<a class="button secondary" href="downloads/application_worksheet_week_{n:02d}_solutions.pdf" download>Solutions PDF ↓</a>'
          f'<button class="quiet-button" type="button" data-reset-week="{n}">Reset this week</button></div>'
          f'<div class="week-progress"><span data-week-progress="{n}">0 of {nq} checked</span><progress value="0" max="{nq}" data-progress-bar="{n}" aria-label="Correct answers in week {n}"></progress></div>'
          f'<section class="week-idea" aria-labelledby="idea-{n}"><h2 class="ref-heading" id="idea-{n}">The idea this week</h2><p>{rich(w["overview"])}</p></section>'
          f'<section class="weekly-reference" aria-label="Skills and key facts for this week"><div class="ref-grid"><div><h2 class="ref-heading">Skills this week</h2><ul>'
          + "".join(f"<li>{rich(s)}</li>" for s in w["skills"]) + '</ul></div><div><h2 class="ref-heading">Key facts</h2><div class="formula-list">'
          + "".join(f"<p>{rich(f)}</p>" for f in w["formulas"]) + f'</div></div></div>{theory}</section>{answer_help}</section>')
    h += "".join(problem_html(p, i) for i, p in enumerate(w["problems"], 1))
    h += ('<section class="week-sources"><p class="eyebrow">Field notes</p><h2>Where the numbers come from</h2><p>Each card lists the published values this week’s problems use, '
          'with a link to the original source and a CSV download. Everything else in a problem is a labeled assumption.</p>'
          + "".join(source_card(k) for k in w["sources"]) + "</section>")
    prev = f'<a href="week-{prev_n:02d}.html">← Week {prev_n}</a>' if prev_n else '<a href="index.html">← Collection</a>'
    nxt = f'<a href="week-{next_n:02d}.html">Week {next_n} →</a>' if next_n else '<a href="index.html">Collection →</a>'
    h += f'<nav class="week-pagination" aria-label="Adjacent weeks">{prev}{nxt}</nav></main></div>' + FOOT
    return h

# ----------------------------------------------------------------- home, sources, acknowledgements
def index_page():
    nprob = sum(len(w["problems"]) for w in DATA["weeks"]); nq = sum(len(p["questions"]) for w in DATA["weeks"] for p in w["problems"])
    cards = "".join(f'<a class="week-card" href="week-{w["week"]:02d}.html" data-week-card="{w["week"]}"><div class="card-top"><span class="week-number">{w["week"]:02d}</span>'
                    f'<span class="tag">3 core problems</span></div><h2>{esc(w["title"])}</h2><p>{esc(w["subtitle"])}</p><div class="mini-progress">'
                    f'<span data-week-progress="{w["week"]}">0 of {sum(len(p["questions"]) for p in w["problems"])} checked</span><span aria-hidden="true">↗</span></div></a>' for w in DATA["weeks"])
    h = head(f"Explore the collection · {TITLE}")
    h += (f'<main id="main"><section class="hero"><div class="hero-copy"><p class="eyebrow">Math 22 · Calculus of several variables · Real data</p>'
          f'<h1>Take several variables<br>around the world.</h1><p class="hero-description">Nine weeks of real questions, from a Swiss funicular to the Okavango Delta and from Typhoon Tip to '
          f'China’s Sky Eye. Use published data to practice partial derivatives, gradients, optimization, and multiple integrals.</p>'
          f'<a class="button primary" href="week-02.html">Start with Week 2 <span aria-hidden="true">↗</span></a><a class="quiet-link" href="#collection">Explore all weeks ↓</a>'
          f'<div class="hero-stats"><span><strong>09</strong> weeks</span><span><strong>{nprob}</strong> problems</span><span><strong>{nq}</strong> answer checks</span></div></div>'
          f'<figure class="field-art world-art"><img src="assets/world-map.svg?v={VER}" alt="World map with a dot for each place the problems visit, from Taranaki in New Zealand to Santa Cruz, and from Chimborazo to Mount Fuji">'
          f'<figcaption>Where the problems take place · land outlines: Natural Earth (public domain)</figcaption></figure></section>'
          f'<section class="collection-section" id="collection"><div class="section-heading"><div><p class="eyebrow">The collection</p><h2>One topic a week, three problems each.</h2></div>'
          f'<p>Every problem is core. Work on paper first, then check your final answers, ask for a hint, or open the full solution.</p></div><div class="week-grid">{cards}</div></section>'
          f'<section class="collection-section" id="theory"><h2>Read the theory</h2><p>Explore the free textbooks <a href="https://openstax.org/details/books/calculus-volume-3">OpenStax <cite>Calculus Volume 3</cite></a> '
          f'(chapters 2, 4, and 5) and <a href="https://scholarworks.gvsu.edu/books/19/"><cite>Active Calculus Multivariable</cite></a>. Each worksheet links to its own readings beside its key facts.</p></section>'
          f'<section class="how-strip"><div><span>01</span><h3>Read the field notes</h3><p>Each problem separates the published numbers from the simplifications the model makes.</p></div>'
          f'<div><span>02</span><h3>Build the mathematics</h3><p>Sketch, predict, and set up the derivative, the constraint, or the integral on paper or a shared whiteboard.</p></div>'
          f'<div><span>03</span><h3>Check and reflect</h3><p>Check each final answer, compare with the worked solution, and discuss what the model leaves out.</p></div></section></main>')
    return h + FOOT

def image_credits_html():
    items = []
    for w in DATA["weeks"]:
        for p in w["problems"]:
            ph = p["photo"]
            lic = f'<a href="{attr(ph["licenseUrl"])}">{esc(ph["license"])}</a>' if ph["licenseUrl"] else esc(ph["license"])
            items.append(f'<li>Week {w["week"]}, {esc(p["title"])}: {esc(ph["credit"])}, {lic}, <a href="{attr(ph["page"])}">Wikimedia Commons</a>. Resized for this site.</li>')
    return ('<section class="source-card" id="image-credits"><h2>Image credits</h2>'
            '<p>Photographs are openly licensed or public domain. Model diagrams are drawn from the problem equations for this collection.</p>'
            f'<ul>{"".join(items)}</ul></section>')

def sources_page():
    h = head(f"Data and sources · {TITLE}")
    h += ('<main id="main" class="sources-main"><p class="eyebrow">Evidence before equations</p><h1>Data with a clear provenance.</h1>'
          '<p class="lead">Measured numbers anchor the questions. Simple models make the calculus visible.</p><div class="provenance-grid">'
          '<article><h2>Published values</h2><p>Measurements, dimensions, formulas, and specifications come from government agencies, official sites, manufacturers, and peer-reviewed papers. Secondary sources are labeled. Each card shows the values used and links to the original.</p></article>'
          '<article><h2>Teaching assumptions</h2><p>Idealized shapes, profiles, and fields are listed under “We assume” in each problem. They are teaching models, not observations or engineering advice.</p></article>'
          '<article><h2>Exact mathematics</h2><p>An answer can be exact for the model while the model is only an approximation of the real thing. Every checked answer is re-derived independently in SymPy.</p></article></div>'
          f'<p>Source pages were consulted on {ACCESSED} (December 2026). Published values are snapshots; no live data are used.</p>'
          '<div class="conversion-note"><h2>Shared conversions</h2><p>1 ft = 0.3048 m · 1 in = 2.54 cm · 1 atm = 101 325 Pa = 1.01325 bar · 1 hPa = 100 Pa · 1 km³ = 10¹² L · 1 ha = 10,000 m²</p>'
          '<p>Problems use local Cartesian coordinates in the stated units. The answer checker grades the stated model, not a real-world forecast.</p></div>')
    h += "".join(source_card(k) for k in sorted(SOURCES, key=lambda k: SOURCES[k]["title"].lower()))
    h += image_credits_html()
    h += ('<section class="source-card"><h2>How the tools work</h2><p>The answer checker evaluates expressions numerically in the browser (no network requests): equivalent forms such as 3/2 and 1.5 pass, '
          'decimals are checked to two decimal places unless a part names another precision, and vector components are checked one by one. Hints are written by hand, not generated. Progress is stored only in this browser’s local storage.</p></section></main>')
    return h + FOOT

ACK_WRITING = [
 ("https://jha-abhinav.github.io/math23b-applications/", "Around the World in 80 Integrals (UCSC Math 23B application worksheets)", "Abhinav Jha",
  "The model for this companion: its page design, answer checker, writing guide, and the playbook used to build this site."),
 ("https://pmc.ncbi.nlm.nih.gov/articles/PMC8840928", "UCLA Life Sciences 30, mathematics for life scientists", "Garfinkel and colleagues, Bulletin of Mathematical Biology (2022)",
  "Building models from plain questions and treating the application as the motivation; cited by the Math 23B playbook."),
 ("https://comap.org/images/resources/free_resources/GAIMME_Report.pdf", "GAIMME: Guidelines for Assessment and Instruction in Mathematical Modeling Education", "SIAM and COMAP",
  "An explicit reconciliation with reality at the end of every problem (here, the “Reality check” step); cited by the Math 23B playbook."),
 ("https://scholarworks.gvsu.edu/books/19/", "Active Calculus Multivariable", "Steven Schlicker, David Austin, and Matthew Boelkins (CC BY-NC-SA 4.0)",
  "The textbook used in several recent UCSC Math 22 sections; motivating questions and insistence on units."),
 ("https://openstax.org/details/books/calculus-volume-3", "Calculus Volume 3", "OpenStax (Gilbert Strang, Edwin Herman, and contributors)", "The free readings linked from every worksheet."),
]

def ack_page():
    lis = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{esc(t)}</a> <span class="ack-who">· {esc(w)}</span><br><span class="ack-what">{esc(x)}</span></li>' for u, t, w, x in ACK_WRITING)
    src = "".join(f'<li><a href="{attr(s["url"])}" target="_blank" rel="noopener">{esc(s["title"])}</a></li>' for k, s in sorted(SOURCES.items(), key=lambda kv: kv[1]["title"].lower()))
    h = head(f"Acknowledgements · {TITLE}")
    h += ('<main id="main" class="sources-main ack-main"><p class="eyebrow">With thanks</p><h1>Acknowledgements</h1><p class="lead">This collection stands on other people’s data, software, and ideas about teaching. This page credits them.</p>'
          '<section class="source-card"><h2>The course</h2><p>The weekly topics follow the UCSC catalog description of Math 22, Introduction to Calculus of Several Variables (functions of several variables, partial derivatives, the chain rule, '
          'gradients and directional derivatives, maxima and minima with Lagrange multipliers, double and triple integrals, change of variables, surface area and volumes), and the order of recent public Math 22 syllabi. '
          f'The collection and this site were designed by {DESIGNER}. It is an independent practice companion, not an official course page.</p></section>'
          f'<section class="source-card"><h2>How the problems are written</h2><p>Each problem tells a short story, separates published data from assumptions, starts the group work with a sketch and a prediction, and ends by checking the answer against reality. '
          f'This approach, and the code of this site, come from the Math 23B collection below.</p><ul class="ack-list">{lis}</ul></section>'
          f'<section class="source-card"><h2>Data</h2><p>Every published value is credited on its problem and on the <a href="sources.html">Data &amp; sources</a> page.</p><ul class="ack-list">{src}</ul></section>'
          '<section class="source-card"><h2>Photographs</h2><p>27 photographs come from Wikimedia Commons under public-domain or Creative Commons licenses. Each is credited under its problem and in the <a href="sources.html#image-credits">image credits</a>. Thank you to the photographers, and to NASA, NOAA, and the other public agencies that release their images freely.</p></section>'
          '<section class="source-card"><h2>Software</h2><ul class="ack-list"><li><a href="https://www.mathjax.org/">MathJax 3</a> <span class="ack-who">· Apache License 2.0</span><br><span class="ack-what">Typesets every formula, from a bundled local copy.</span></li>'
          '<li><a href="https://github.com/arnog/mathlive">MathLive</a> <span class="ack-who">· Arno Gourdol · MIT License</span><br><span class="ack-what">The visual math editor in each answer box.</span></li>'
          '<li><a href="https://www.naturalearthdata.com/">Natural Earth</a> <span class="ack-who">· Public domain</span><br><span class="ack-what">Land outlines for the home-page map.</span></li>'
          '<li><a href="https://commons.wikimedia.org/">Wikimedia Commons</a> <span class="ack-who">· The Wikimedia Foundation and the individual photographers credited on the sources page</span><br><span class="ack-what">Openly licensed and public-domain photographs.</span></li>'
          '<li><a href="https://www.sympy.org/">Python, SymPy, NumPy, and Matplotlib</a> <span class="ack-who">· Their open-source communities</span><br><span class="ack-what">Independent derivation of every checked answer and every model figure.</span></li>'
          '<li><a href="https://www.tug.org/texlive/">LaTeX (TeX Live, XeLaTeX)</a> <span class="ack-who">· Its authors and maintainers</span><br><span class="ack-what">The worksheet and solution PDFs.</span></li>'
          '<li><a href="https://pages.github.com/">GitHub Pages</a> <span class="ack-who">· GitHub</span><br><span class="ack-what">Hosting.</span></li></ul></section>'
          '<section class="source-card"><h2>Titles</h2><p>The collection’s name follows its sibling, <i>Around the World in 80 Integrals</i>, and through it Jules Verne’s <i>Around the World in Eighty Days</i>. '
          'The weekly subtitles borrow from John Steinbeck (<i>Of Mice and Men</i>), Thomas Hardy (<i>Far from the Madding Crowd</i>), Jane Austen (<i>Sense and Sensibility</i>), Aldous Huxley (<i>Brave New World</i>), '
          'Charles Dickens (<i>Great Expectations</i>), Ernest Hemingway (<i>The Sun Also Rises</i>), Gabriel García Márquez (<i>Love in the Time of Cholera</i>), E. M. Forster (<i>A Room with a View</i>), '
          'and Jules Verne again (<i>Twenty Thousand Leagues Under the Seas</i>).</p></section>'
          '<section class="source-card"><h2>How this was made</h2><p>Research, drafting, coding, and checking were done with the help of Claude, an AI model by Anthropic, under the designer’s direction, '
          'following the Math 23B project’s playbook. Every source was opened and read, and every checked answer is re-derived independently in SymPy. The designer has the final say on all content.</p></section></main>')
    return h + FOOT

# ----------------------------------------------------------------- docs
def data_sources_md():
    out = [f"# Data sources for {TITLE}\n", f"All pages accessed {ACCESSED}. Values are quoted as published; secondary sources are labeled in their notes.\n"]
    for w in DATA["weeks"]:
        out.append(f"\n## Week {w['week']}: {w['title']}\n")
        for k in w["sources"]:
            s = SOURCES[k]
            out.append(f"\n### {s['title']}\n\n- URL: {s['url']}\n- Kind: {s['kind']}\n- Note: {s['note']}\n- Used in: " +
                       ", ".join(f"{p['id']} ({p['title']})" for p in w["problems"] if k in p["sources"]) + "\n\n| " + " | ".join(s["headers"]) + " |\n|" + "---|" * len(s["headers"]) + "\n" +
                       "".join("| " + " | ".join(c.replace("|", "\\|") for c in r) + " |\n" for r in s["rows"]))
    return "".join(out)

def skill_md():
    out = ["# Skill coverage\n\nEach week’s skills (from the UCSC catalog description and recent public Math 22 syllabi) and where every skill is practiced: in a numbered step, or (weeks not yet written in steps) in a checked part (a, b, c) or a whiteboard checklist item.\n"]
    for w in DATA["weeks"]:
        out.append(f"\n## Week {w['week']}: {w['title']}\n\n| Skill | Practiced in |\n|---|---|\n")
        for i, s in enumerate(w["skills"]):
            out.append(f"| {s.replace('|', '/')} | {SKILL_MAP[w['week']][i]} |\n")
    return "".join(out)

SKILL_MAP = {
 2: ["p1 steps 1 and 2; p2 step 1", "p1 steps 1, 3, and 4; p2 step 4", "p2 step 2; p3 step 1", "p3 steps 1 to 4"],
 3: ["p1 steps 1 and 3; p3 step 1", "p1 steps 2 and 4; p2 steps 1, 2, and 4; p3 step 2", "p1 step 3; p2 step 3", "p3 steps 3 to 5"],
 4: ["p1 steps 2 and 3; p2 steps 2 and 3; p3 steps 2 and 3", "p1 step 5; p2 steps 3 and 5; p3 steps 2 and 3", "p1 step 4", "p1 step 5; p2 step 4; p3 steps 4 and 5"],
 5: ["p1 steps 2 and 3", "p1 steps 3 to 5; p2 steps 2 to 5", "p3 steps 1 to 3", "p3 steps 2 and 3"],
 6: ["p1 step 1; p2 step 1; p3 step 1", "p1 steps 3 and 5; p2 step 2", "p1 steps 2 and 4; p2 step 3; p3 steps 3 and 4", "p2 step 2; p3 steps 2 to 5"],
 7: ["p1 step 2; p2 step 1; p3 step 2", "p1 step 4; p2 steps 2, 3, and 5", "p1 steps 1 to 5", "p3 steps 3 to 5"],
 8: ["p1 step 1; p2 step 2; p3 step 1", "p1 steps 2, 3, and 5; p2 steps 3 and 4; p3 steps 2 and 3", "p1 step 4; p3 step 2", "p1 step 2; p2 step 2; p3 step 4"],
 9: ["p1 steps 1 and 4", "p1 steps 2, 3, and 5; p2 step 4", "p2 steps 1 to 3", "p3 steps 1 to 3"],
 10: ["p1 steps 1 to 4", "p2 steps 1 to 4", "p3 steps 1 to 5", "p1 step 4; p2 steps 1 and 5; p3 step 2"],
}

# ----------------------------------------------------------------- main
def main():
    global DATA, VER
    DATA = workbook()
    (ROOT / "workbook.json").write_text(json.dumps(DATA, ensure_ascii=False, indent=1))
    (DIST / "assets/workbook.js").write_text("window.WORKBOOK=" + json.dumps(slim(DATA), ensure_ascii=False, separators=(",", ":")) + ";")
    VER = version()
    weeks = [w["week"] for w in DATA["weeks"]]
    for j, w in enumerate(DATA["weeks"]):
        (DIST / f"week-{w['week']:02d}.html").write_text(week_page(w, weeks[j - 1] if j else None, weeks[j + 1] if j + 1 < len(weeks) else None))
    (DIST / "index.html").write_text(index_page())
    (DIST / "sources.html").write_text(sources_page())
    (DIST / "acknowledgements.html").write_text(ack_page())
    (DIST / "downloads/data").mkdir(parents=True, exist_ok=True)
    for k, s in SOURCES.items():
        with open(DIST / "downloads/data" / f"{k}.csv", "w", newline="") as f:
            cw = csv.writer(f); cw.writerow(["# " + s["title"], s["url"]]); cw.writerow(s["headers"]); cw.writerows(s["rows"])
    shutil.copy(ROOT / "LICENSE", DIST / "LICENSE.txt")
    (DIST / ".nojekyll").write_text("")
    (ROOT / "DATA_SOURCES.md").write_text(data_sources_md())
    (ROOT / "SKILL_COVERAGE.md").write_text(skill_md())
    print(f"Built {len(weeks)} week pages, {sum(len(w['problems']) for w in DATA['weeks'])} problems, {len(SOURCES)} sources (v={VER}).")

if __name__ == "__main__":
    main()
