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
from course import (NUMBER, TITLE, STORE, SUBJECT, SYMBOL, HERO, READINGS, TEXTBOOKS, ENTRY_TIPS, CONVERSIONS,  # noqa: E402
                    COURSE_NOTE, TITLE_NOTE, SKILL_MAP)

COURSE = f"Math {NUMBER} / Application Worksheets"
DESIGNER = '<a href="https://abhinav_jha.codeberg.page/">Abhinav Jha</a>'
DESC = f"{TITLE}: UCSC Math {NUMBER} ({SUBJECT}) application worksheets with real data from around the world, answer checks, hints, and worked solutions."
CHECKED = "December 2026"
PDF_NOTE = "<p>The PDFs are tagged for screen readers: headings, lists, tables, and links are marked, figures have descriptions, and formulas are written out in words. Their answer spaces are for printing or for writing on a tablet, and cannot be filled in from the keyboard. The web pages hold the same work with boxes that you can type in, hints, and formulas that you can explore part by part, so they are the better choice with a screen reader.</p>"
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
    """What the page scripts need to check answers, without the prose. Names are plain text, for messages."""
    def question(q):
        out = {"id": q["id"], "kind": q["kind"], "hints": q["hints"]}
        if q["kind"] == "fields":
            return out | {"fields": [{k: f[k] for k in ("name", "expected", "decimals", "at") if k in f} for f in q["fields"]]}
        if q["kind"] == "matrix":
            out |= {"compare": q["compare"], "rows": [spoken(r) for r in q["rows"]] if q["rows"] else None} | ({"decimals": q["decimals"]} if "decimals" in q else {})
        return out | {"expected": q["expected"]}
    return {"weeks": [{"week": w["week"], "problems": [{"id": p["id"], "questions": [question(q) for q in p["questions"]]} for p in w["problems"]]} for w in data["weeks"]]}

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
        if hit and not (hit[0] == "\\" and m[i + len(hit):i + len(hit) + 1].isalpha()):
            pieces.append(cur); cur = ""
        cur += c; i += 1
    pieces.append(cur)
    return [p for p in pieces if p]

def math_chunks(m, limit=40):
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

# ----------------------------------------------------------------- math in words, for the names of answer boxes
WORDS = {"cdot": "dot", "times": "times", "partial": "partial", "nabla": "gradient of", "det": "determinant of", "dim": "dimension of", "Nul": "null space of", "Col": "column space of", "tr": "trace of", "rank": "rank of",
         "cos": "cosine of", "sin": "sine of", "tan": "tangent of", "int": "integral", "varphi": "phi", "ge": "is at least", "le": "is at most", "neq": "is not"}
PLAIN = {"μ": "mu", "λ": "lambda", "θ": "theta", "φ": "phi", "Ω": "Omega", "ρ": "rho", "α": "alpha"}

def spoken(s):
    """Text with $math$ as a screen reader should say it: "$c_{TT}=$" becomes "c sub TT", "$A^{-1}$" "A inverse". It
    knows the short formulas used in labels and options; everything else on the page reaches screen readers as MathML."""
    def math(m):
        t = re.sub(r"\\[,;! ]", " ", m[1]).replace("\\{", "{").replace("\\}", "}")
        t = re.sub(r"\\(?:mathbf|mathrm|mathbb|overrightarrow)\s*(?:\{((?:[^{}]|\{[^{}]*\})*)\}|(\w))", lambda k: " " + (k[1] or k[2]) + " ", t)
        t = re.sub(r"\\operatorname\{(\w+)\}", r"\\\1 ", t).replace("^\\circ", " degrees").replace("'", " prime")
        t = re.sub(r"\|([^|]+)\|", r" size of \1", t)
        t = re.sub(r"\bd\\", r"d \\", t)
        t = re.sub(r"\\([a-zA-Z]+)", lambda k: f" {WORDS.get(k[1], k[1])} ", t)
        t = re.sub(r"integral\s*_(\w)\^(\w)", r"integral from \1 to \2 of ", t)
        t = re.sub(r"\s*_\s*(?:\{([^{}]*)\}|(\w))", lambda k: " sub " + (k[1] or k[2]) + " ", t)
        for power, word in ((r"\{-1\}", "inverse"), ("T", "transpose"), ("2", "squared"), ("3", "cubed")):
            t = re.sub(r"\s*\^" + power, f" {word} ", t)
        t = re.sub(r"\s*\^(?:\{([^{}]*)\}|(\w))", lambda k: " to the power " + (k[1] or k[2]) + " ", t)
        for sign, word in (("/", "over"), ("+", "plus"), ("=", "equals"), ("-", "minus"), (">", "is greater than"), ("<", "is less than")):
            t = t.replace(sign, f" {word} ")
        return t.replace(",", ", ")
    t = re.sub(r"\$([^$]*)\$", math, s)
    t = re.sub("[₀-₉]+", lambda k: " sub " + "".join(str("₀₁₂₃₄₅₆₇₈₉".index(c)) for c in k[0]), t)
    t = "".join(PLAIN.get(c, c) for c in t).replace("R cubed", "R 3")
    t = re.sub(r"\b(\w{1,2})_(\w+)", r"\1 sub \2", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\s+([,.)\]])", r"\1", t).replace("( ", "(").replace("[ ", "[")
    return re.sub(r"(?: equals)?\s*:?$", "", t).strip()

def box_name(f):
    """The visible words before a box come first, then what the box is for, unless that repeats them."""
    lead, name = spoken(f["lead"]), spoken(f["name"].replace("/", " over ").replace("=", "equals"))
    core = re.sub(r"^the (?:formula for )?|^the value along ", "", name)
    return lead if core.lower() in lead.lower() else f"{lead}, {name}"

def heard(s):
    """Math inside a name (a table heading, an option): shown to the eye, and given to screen readers in words."""
    return f'<span aria-hidden="true">{rich(s)}</span><span class="sr-only">{esc(spoken(s))}</span>' if "$" in s else rich(s)

# ----------------------------------------------------------------- page chrome
def version(slimmed):
    h = hashlib.sha1()
    for folder in ("", "figures", "photos"):
        for f in sorted((DIST / "assets" / folder).glob("*.*")):
            if f.is_file(): h.update(f.read_bytes())
    h.update(json.dumps(slimmed).encode())
    return h.hexdigest()[:10]

def arrow(c):
    """An arrow is decoration: screen readers skip it."""
    return f'<span aria-hidden="true">{c}</span>'

def hidden(text):
    """Words that only screen readers need, such as which of many equal links this is."""
    return f'<span class="sr-only">{esc(text)}</span>'

NAV = [("index.html", "All weeks"), ("sources.html", "Data &amp; sources"), ("acknowledgements.html", "Acknowledgements")]

def head(title, page):
    v = VER
    scripts = "".join(f'<script src="assets/{f}?v={v}" defer></script>' for f in ("workbook.js", "checker.js", "app.js", "mathjax-config.js", "vendor/mathjax/startup.js"))
    nav = "".join(f'<a href="{u}"{" aria-current=\"page\"" if u == page else ""}>{t}</a>' for u, t in NAV)
    return (f'<!doctype html><html lang="en" data-store="{STORE}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<meta name="referrer" content="strict-origin-when-cross-origin"><meta name="description" content="{attr(DESC)}">'
            f'<title>{esc(title)}</title><link rel="icon" href="assets/favicon.svg" type="image/svg+xml">'
            f'<link rel="stylesheet" href="assets/style.css?v={v}"><script src="assets/layout.js?v={v}"></script>{scripts}</head>'
            f'<body><a class="skip-link" href="#main">Skip to content</a>'
            f'<header class="site-header"><a class="brand" href="index.html"><span class="brand-mark" aria-hidden="true">{SYMBOL}</span>'
            f'<span>{TITLE}<small>{COURSE}</small></span></a><nav aria-label="Main">{nav}</nav></header>')

FOOT = (f'<footer class="site-footer"><p>Practice with a place in mind.</p><span>Designed by {DESIGNER} · <a href="LICENSE.txt">MIT License</a> · '
        f'<a href="acknowledgements.html">Acknowledgements</a> · <a href="accessibility.html">Accessibility</a> · Math {NUMBER} independent course companion · No sign-in required</span>'
        f'<a href="sources.html">Data and sources</a></footer><div class="toast" role="status"></div></body></html>')

# ----------------------------------------------------------------- source cards
def source_card(key, tag="article", level=3):
    s = SOURCES[key]
    rows = "".join("<tr>" + "".join(f'<th scope="row">{rich(c)}</th>' if j == 0 else f"<td>{rich(c)}</td>" for j, c in enumerate(r)) + "</tr>" for r in s["rows"])
    of = hidden(f': {s["title"]}')
    return (f'<{tag} class="source-card" id="source-{key}"><h{level}><span class="eyebrow">{esc(s["kind"])}</span>{esc(s["title"])}</h{level}>'
            f'<p>{rich(s["note"])}</p><div class="table-wrap"><table aria-label="{attr("Values from " + s["title"])}"><thead><tr>' + "".join(f'<th scope="col">{esc(h)}</th>' for h in s["headers"]) +
            f'</tr></thead><tbody>{rows}</tbody></table></div><a class="text-link" href="{attr(s["url"])}">Read the source{of} {arrow("↗")}</a> '
            f'<a class="text-link" href="downloads/data/{key}.csv" download>Download CSV{of} {arrow("↓")}</a></{tag}>')

# ----------------------------------------------------------------- week page
ANSWER_HELP = ('<details class="answer-help"><summary>Entering answers</summary><ul>'
    + "".join(f"<li>{x}</li>" for x in ("Type numbers or formulas, such as 3/2, 1.5, sqrt(2), or (5 - 2c)/3. Leave out units.",
                                        "Round decimals to two places, unless the box says otherwise.", *ENTRY_TIPS)) +
    '</ul><p>Your answers stay in this browser.</p></details>')

PRECISION = {4: "to four decimal places", 3: "to three decimal places", 2: "to two decimal places", 1: "to one decimal place", 0: "to the nearest whole number", -1: "to the nearest 10", -2: "to the nearest 100"}

def cell_html(q, name, described=""):
    return (f'<input type="text" data-cell aria-label="{attr(name)}" aria-describedby="{described}feedback-{q["id"]}" autocomplete="off" autocapitalize="off" spellcheck="false">')

def matrix_html(q):
    cols, rows, bar = q["cols"], q["rows"], q["bar"]
    line = lambda j: ' class="after-bar"' if bar is not None and j == bar else ""
    head_row = ""
    if cols:
        head_row = "<thead><tr>" + ("<td></td>" if rows else "") + "".join((f'<th scope="col"{line(j)}>{heard(c)}</th>' if c else f"<td{line(j)}></td>") for j, c in enumerate(cols)) + "</tr></thead>"
    body = ""
    for i, row in enumerate(q["expected"]):
        row_name = f"row {spoken(rows[i])}" if rows else f"row {i + 1}"
        col_name = lambda j: (f"column {spoken(cols[j])}" if cols[j] else "right-hand side") if cols else f"column {j + 1}"
        names = [col_name(j) if len(q["expected"]) == 1 and cols else f"{row_name}, {col_name(j)}" for j in range(len(row))]
        body += "<tr>" + (f'<th scope="row">{heard(rows[i])}</th>' if rows else "") + "".join(f"<td{line(j)}>{cell_html(q, names[j])}</td>" for j in range(len(row))) + "</tr>"
    note = f'<p class="entry-note">{esc(q["note"])}</p>' if q["note"] else ""
    return f'<div class="matrix-wrap"><table class="matrix-entry" aria-labelledby="prompt-{q["id"]}">{head_row}<tbody>{body}</tbody></table></div>{note}'

def fields_html(q):
    out = ""
    for i, f in enumerate(q["fields"]):
        value = numeric(f["expected"]) if "decimals" in f else None
        note = PRECISION[f["decimals"]] if value is not None and value != round(value, f["decimals"]) else ""
        about = f'<span class="field-about" id="about-{q["id"]}-{i}">' + (f'<span class="answer-unit">{rich(f["units"])}</span>' if f["units"] else "") + (f" <small>{note}</small>" if note else "") + "</span>" if f["units"] or note else ""
        out += (f'<label class="field{" field-formula" if "at" in f else ""}"><span class="field-lead">{rich(f["lead"])}</span>'
                + cell_html(q, box_name(f), f'about-{q["id"]}-{i} ' if about else "") + about + "</label>")
    return f'<div class="field-list">{out}</div>'

def question_html(q):
    qid = q["id"]
    part = f'<span class="part-label">{hidden("Part ")}{q["label"]}</span>' if q["label"] else ""
    h = f'<div class="question" role="group" aria-labelledby="prompt-{qid}" data-question="{qid}"><p class="prompt" id="prompt-{qid}">{part}{rich(q["prompt"])}</p><form data-answer-form="{qid}">'
    if q["kind"] == "choice":
        h += f'<div class="choices" role="radiogroup" aria-labelledby="prompt-{qid}" aria-describedby="feedback-{qid}">'
        h += "".join(f'<label><input type="radio" name="{qid}" value="{i}"><span>{heard(o)}</span></label>' for i, o in enumerate(q["options"])) + "</div>"
    else:
        h += matrix_html(q) if q["kind"] == "matrix" else fields_html(q)
    h += (f'<div class="answer-actions"><button class="button check-button" type="submit">Check answer</button>'
          f'<button class="hint-button" type="button" data-hint="{qid}" aria-controls="hints-{qid}" aria-expanded="false">Need a hint?</button></div>'
          f'<p class="feedback" id="feedback-{qid}" role="status"></p></form>'
          f'<div aria-live="polite"><div class="hint-panel" id="hints-{qid}" hidden><p class="hint-label">A step in the right direction</p><ol></ol></div></div></div>')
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
    """The idea in the field, then in the mathematics. The labels appear only where there are two sides to tell apart."""
    if not s["algebra"]:
        return f'<p class="step-text">{rich(s["scene"])}</p>'
    return "".join(f'<p class="step-text"><strong class="view">{esc(v)}.</strong> {rich(t)}</p>' for v, t in zip(p["views"], (s["scene"], s["algebra"])))

def step_html(p, s, i):
    """Paragraph, then its own check, then the same step worked out."""
    checks = {q["id"]: q for q in p["questions"]}
    h = (f'<section class="step" id="{s["id"]}"><h3 class="step-title"><span class="step-number">Step {i}{hidden(":")}</span> {esc(s["title"])}</h3>'
         + step_text(p, s) + "".join(question_html(checks[c]) for c in s["checks"]))
    h += (f'<details class="step-worked" data-solution="{s["id"]}"><summary>See this step worked out{hidden(f", Step {i}")}</summary><div>'
          + "".join(f"<p>{rich(w)}</p>" for w in s["worked"]) + "</div></details>")
    if s["picture"]:
        h += f'<details class="step-worked step-picture" data-picture="{s["id"]}"><summary>Compare your work with the picture{hidden(f", Step {i}")}</summary>{figure_html(p)}</details>'
    return with_link(h, p["id"], data_name(p)) + "</section>"

def problem_html(p, i):
    """A problem as one line of reasoning: context, data and assumptions, then the steps in order."""
    ms = p["modelSpec"]
    src_links = " · ".join(f'<a href="#source-{k}">{esc(SOURCES[k]["title"])}</a>' for k in p["sources"])
    lis = lambda xs: "".join(f"<li>{rich(x)}</li>" for x in xs)
    return (f'<article class="problem-card" id="{p["id"]}" aria-labelledby="{p["id"]}-title"><p class="eyebrow">Problem {i:02d} · {esc(p["region"])}</p>'
            f'<h2 id="{p["id"]}-title">{esc(p["title"])}</h2><p class="eyebrow place-line">{esc(p["place"])}</p>'
            f'{photo_html(p)}<p class="problem-context">{rich(p["context"])}</p>'
            f'<div class="model-panel"><h3 class="model-title">What we start from</h3><div class="model-grid">'
            f'<div class="model-step" id="{p["id"]}-data" tabindex="-1"><h4>{esc(data_name(p).capitalize())}</h4><ul>{lis(ms["data"])}</ul><p class="source-links">Source: {src_links}</p></div>'
            f'<div class="model-step"><h4>Assumptions</h4><ul>{lis(ms["assume"])}</ul></div></div></div>'
            + "".join(step_html(p, s, j) for j, s in enumerate(p["steps"], 1))
            + f'<section class="closing"><h3>What you have found</h3><p>{rich(p["closing"])}</p></section></article>')

def week_page(w, prev_n, next_n):
    n = w["week"]; nq = sum(len(p["questions"]) for p in w["problems"])
    side = "".join(f'<a href="week-{x["week"]:02d}.html"{" aria-current=\"page\"" if x["week"] == n else ""}><span class="week-short">{hidden("Week ")}{x["week"]:02d}</span> <span class="week-name">{esc(x["title"])}</span></a>' for x in DATA["weeks"])
    theory = f'<h2 class="ref-heading">Read the theory</h2><p>{READINGS}</p><ul>' + "".join(f'<li><a href="{attr(u)}">{esc(t)}</a></li>' for t, u in w["theory"]) + "</ul>"
    pdf = f"downloads/application_worksheet_week_{n:02d}"
    h = head(f"Week {n} · {w['title']} · {TITLE}", f"week-{n:02d}.html")
    h += (f'<div class="learning-layout"><aside class="week-sidebar" id="week-sidebar" aria-label="Weeks"><button class="sidebar-toggle" type="button" data-sidebar-toggle aria-controls="week-sidebar" aria-expanded="true">{arrow("«")} Hide weeks</button>'
          f'<a class="back-link" href="index.html">{arrow("←")} The collection</a><p class="eyebrow">Your field guide</p><nav aria-label="Weeks">{side}</nav>'
          f'<div class="sidebar-note"><strong>One step at a time.</strong><p>Work it on paper, check it, then go on.</p></div></aside>'
          f'<main id="main" class="week-main" tabindex="-1"><button class="sidebar-reopen" type="button" data-sidebar-toggle aria-controls="week-sidebar" aria-expanded="false">{arrow("☰")} Show weeks</button>'
          f'<div class="week-intro"><p class="eyebrow">Application Worksheets / Week {n:02d}</p><h1>{esc(w["title"])}</h1><p class="week-subtitle">{esc(w["subtitle"])}</p>'
          f'<div class="week-tools"><a class="button primary" href="{pdf}.pdf" download>Worksheet PDF {arrow("↓")}</a>'
          f'<a class="button secondary" href="{pdf}_solutions.pdf" download>Solutions PDF {arrow("↓")}</a>'
          f'<button class="quiet-button" type="button" data-reset-week="{n}">Reset this week</button></div>'
          f'<div class="week-progress"><span data-week-progress="{n}">0 of {nq} checked</span><progress value="0" max="{nq}" data-progress-bar="{n}" aria-label="Correct answers in week {n}"></progress></div>'
          f'<div class="week-idea"><h2 class="ref-heading">The idea this week</h2><p>{rich(w["overview"])}</p></div>'
          f'<div class="weekly-reference"><div class="ref-grid"><div><h2 class="ref-heading">Skills this week</h2><ul>'
          + "".join(f"<li>{rich(s)}</li>" for s in w["skills"]) + '</ul></div><div><h2 class="ref-heading">Key facts</h2><ul class="formula-list">'
          + "".join(f"<li>{rich(f)}</li>" for f in w["formulas"]) + f'</ul></div></div>{theory}</div>{ANSWER_HELP}</div>')
    h += "".join(problem_html(p, i) for i, p in enumerate(w["problems"], 1))
    h += ('<section class="week-sources"><p class="eyebrow">Field notes</p><h2>Where the numbers come from</h2><p>Each card lists the published values this week’s problems use, '
          'with a link to the original source and a CSV download. Everything else in a problem is a labeled assumption.</p>'
          + "".join(source_card(k) for k in w["sources"]) + "</section>")
    prev = f'<a href="week-{prev_n:02d}.html">{arrow("←")} Week {prev_n}</a>' if prev_n else f'<a href="index.html">{arrow("←")} The collection</a>'
    nxt = f'<a href="week-{next_n:02d}.html">Week {next_n} {arrow("→")}</a>' if next_n else f'<a href="index.html">The collection {arrow("→")}</a>'
    return h + f'<nav class="week-pagination" aria-label="Previous and next week">{prev}{nxt}</nav></main></div>' + FOOT

# ----------------------------------------------------------------- home, sources, acknowledgements, accessibility
def index_page():
    nprob = sum(len(w["problems"]) for w in DATA["weeks"]); nq = sum(len(p["questions"]) for w in DATA["weeks"] for p in w["problems"])
    cards = "".join(f'<a class="week-card" href="week-{w["week"]:02d}.html"><span class="card-top"><span class="week-number">{hidden("Week ")}{w["week"]:02d}</span>'
                    f'<span class="tag">3 problems</span></span><h3>{esc(w["title"])}</h3><p>{esc(w["subtitle"])}</p><span class="mini-progress">'
                    f'<span data-week-progress="{w["week"]}">0 of {sum(len(p["questions"]) for p in w["problems"])} checked</span>{arrow("↗")}</span></a>' for w in DATA["weeks"])
    how = [("Start from real numbers", "Each problem lists its published values with their sources, and says what it assumes."),
           ("Take one step at a time", f"Each step gives one idea twice: as the field sees it, and as {SUBJECT}. Work it on paper."),
           ("Check, then go on", "Every step has its own check, a hint, and a worked version. The last lines say what you have found.")]
    h = head(f"Explore the collection · {TITLE}", "index.html")
    return h + (f'<main id="main" tabindex="-1"><section class="hero"><div class="hero-copy"><p class="eyebrow">{HERO["eyebrow"]}</p><h1>{HERO["title"]}</h1><p class="hero-description">{HERO["text"]}</p>'
          f'<a class="button primary" href="week-02.html">Start with Week 2 {arrow("↗")}</a><a class="quiet-link" href="#collection">Explore all weeks {arrow("↓")}</a>'
          f'<div class="hero-stats"><span><strong>{len(DATA["weeks"])}</strong> weeks</span> <span><strong>{nprob}</strong> problems</span> <span><strong>{nq}</strong> answer checks</span></div></div>'
          f'<figure class="field-art world-art"><img src="assets/world-map.svg?v={VER}" alt="{attr(HERO["map"])}">'
          f'<figcaption>Where the problems take place · land outlines: Natural Earth (public domain)</figcaption></figure></section>'
          f'<section class="collection-section" id="collection"><div class="section-heading"><div><p class="eyebrow">The collection</p><h2>One topic a week, three problems each.</h2></div>'
          f'<p>Work each step on paper, check it, and go on.</p></div><div class="week-grid">{cards}</div></section>'
          f'<section class="collection-section" id="theory"><h2>Read the theory</h2><p>{READINGS} Each worksheet links to its own sections beside its key facts.</p></section>'
          f'<section class="how-strip"><h2 class="sr-only">How it works</h2>' + "".join(f'<div><span aria-hidden="true">{i:02d}</span><h3>{t}</h3><p>{x}</p></div>' for i, (t, x) in enumerate(how, 1)) + "</section></main>") + FOOT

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

def text_page(title, page, eyebrow, heading, lead, body, cls=""):
    return (head(f"{title} · {TITLE}", page) + f'<main id="main" tabindex="-1" class="sources-main{cls}"><p class="eyebrow">{eyebrow}</p><h1>{heading}</h1><p class="lead">{lead}</p>{body}</main>' + FOOT)

def card(title, body):
    return f'<section class="source-card"><h2>{title}</h2>{body}</section>'

def sources_page():
    body = ('<div class="provenance-grid">'
          '<div><h2>Published values</h2><p>Measurements, dimensions, formulas, and specifications come from government agencies, official sites, manufacturers, and peer-reviewed papers. Secondary sources are labeled. Each card shows the values used and links to the original.</p></div>'
          '<div><h2>Teaching assumptions</h2><p>Simplifications are listed under “Assumptions” in each problem, and invented numbers are labeled as invented. They are teaching models, not observations or engineering advice.</p></div>'
          '<div><h2>Exact mathematics</h2><p>An answer can be exact for the model while the model is only an approximation of the real thing. Every checked answer is re-derived independently in SymPy.</p></div></div>'
          f'<p>Source pages were consulted on {ACCESSED} (December 2026). Published values are snapshots; no live data are used.</p>'
          f'<div class="conversion-note"><h2>Shared conversions</h2><p>{CONVERSIONS}</p>'
          '<p>Each problem states its own coordinates and units. The answer checker grades the stated model, not a real-world forecast.</p></div>')
    body += "".join(source_card(k, level=2) for k in sorted(SOURCES, key=lambda k: SOURCES[k]["title"].lower())) + image_credits_html()
    body += card("How the tools work", '<p>The answer checker evaluates expressions numerically in the browser (no network requests): equivalent forms such as 3/2 and 1.5 pass, '
          'decimals are checked to two places unless a box names another precision, and a matrix or a list of boxes is checked as a whole. Progress is stored only in this browser’s local storage.</p>')
    return text_page("Data and sources", "sources.html", "Evidence before equations", "Data with a clear provenance.",
                     f"Measured numbers anchor the questions. Simple models make the {SUBJECT} visible.", body)

def ack_page():
    entry = lambda u, t, who, what: f'<li><a href="{attr(u)}">{esc(t)}</a> <span class="ack-who">· {esc(who)}</span><br><span class="ack-what">{esc(what)}</span></li>'
    sources = "".join(f'<li><a href="{attr(s["url"])}">{esc(s["title"])}</a></li>' for s in sorted(SOURCES.values(), key=lambda s: s["title"].lower()))
    writing = [
        ("https://jha-abhinav.github.io/math23b-applications/", "Around the World in 80 Integrals (UCSC Math 23B application worksheets)", "Abhinav Jha", "The model for this companion: its page design, answer checker, and the playbook used to build this site."),
        ("https://pmc.ncbi.nlm.nih.gov/articles/PMC8840928", "UCLA Life Sciences 30, mathematics for life scientists", "Garfinkel and colleagues, Bulletin of Mathematical Biology (2022)", "Building models from plain questions and treating the application as the motivation."),
        ("https://comap.org/images/resources/free_resources/GAIMME_Report.pdf", "GAIMME: Guidelines for Assessment and Instruction in Mathematical Modeling Education", "SIAM and COMAP", "Comparing a model’s result with reality."),
        ("https://ies.ed.gov/ncee/WWC/PracticeGuide/1", "Organizing Instruction and Study to Improve Student Learning", "Pashler and colleagues, Institute of Education Sciences (2007)", "Concrete and abstract side by side, worked examples, and questions that ask why."),
        *TEXTBOOKS]
    software = [
        ("https://www.mathjax.org/", "MathJax 3", "Apache License 2.0", "Typesets every formula, and gives it to screen readers as MathML, from a bundled local copy."),
        ("https://www.naturalearthdata.com/", "Natural Earth", "Public domain", "Land outlines for the home-page map."),
        ("https://commons.wikimedia.org/", "Wikimedia Commons", "The Wikimedia Foundation and the photographers credited on the sources page", "Openly licensed and public-domain photographs."),
        ("https://www.sympy.org/", "Python, SymPy, NumPy, and Matplotlib", "Their open-source communities", "Independent derivation of every checked answer and every model figure."),
        ("https://github.com/dequelabs/axe-core", "axe-core", "Deque Systems · Mozilla Public License 2.0", "Automated accessibility checks. It is used for testing and is not part of the site."),
        ("https://www.tug.org/texlive/", "LaTeX (TeX Live)", "Its authors and maintainers", "The worksheet and solution PDFs."),
        ("https://github.com/Speech-Rule-Engine/speech-rule-engine", "Speech Rule Engine", "Volker Sorge and contributors", "The formulas of the PDFs in words."),
        ("https://pages.github.com/", "GitHub Pages", "GitHub", "Hosting.")]
    ul = lambda xs: '<ul class="ack-list">' + "".join(entry(*x) for x in xs) + "</ul>"
    body = (card("The course", f"<p>{COURSE_NOTE} The collection and this site were designed by {DESIGNER}. It is an independent practice companion, not an official course page.</p>")
          + card("How the problems are written", "<p>Each problem separates published data from assumptions and moves in steps. A step says one idea twice, in the language of the field and in the language of mathematics, and then checks it. "
                 "The code of this site began with the Math 23B collection below.</p>" + ul(writing))
          + card("Data", f'<p>Every published value is credited on its problem and on the <a href="sources.html">Data &amp; sources</a> page.</p><ul class="ack-list">{sources}</ul>')
          + card("Photographs", f'<p>{sum(len(w["problems"]) for w in DATA["weeks"])} photographs come from Wikimedia Commons under public-domain or Creative Commons licenses. Each is credited under its problem and in the <a href="sources.html#image-credits">image credits</a>. Thank you to the photographers, and to NASA, NOAA, and the other public agencies that release their images freely.</p>')
          + card("Software", ul(software)) + card("Titles", f"<p>{TITLE_NOTE}</p>")
          + card("How this was made", "<p>Research, drafting, coding, and checking were done with the help of Claude, an AI model by Anthropic, under the designer’s direction. "
                 "Every source was opened and read, and every checked answer is re-derived independently in SymPy. The designer has the final say on all content.</p>"))
    return text_page("Acknowledgements", "acknowledgements.html", "With thanks", "Acknowledgements", "This collection stands on other people’s data, software, and ideas about teaching. This page credits them.", body, " ack-main")

def accessibility_page():
    li = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    body = (card("What we aim for", '<p>This site is built to meet the <a href="https://www.w3.org/TR/WCAG21/">Web Content Accessibility Guidelines (WCAG) 2.1</a>, Level AA. '
                 'That is the standard in the <a href="https://www.ada.gov/resources/2024-03-08-web-rule/">rule on web accessibility</a> under Title II of the Americans with Disabilities Act.</p>')
          + card("How to use it", li(["Everything works with a keyboard. Tab moves between boxes and buttons, Enter checks an answer, and the first link on each page skips to the content.",
                 "Formulas carry MathML, which screen readers such as JAWS, NVDA with MathCAT, and VoiceOver can read and explore.",
                 "Every answer box has a name in words. After a check, the result and the names of the boxes to look at again are announced.",
                 "Pages reflow on small screens and at 400% zoom, and motion is switched off when your system asks for less of it.",
                 "Every photograph and diagram has a description in words, and no diagram uses color alone."]))
          + card("The PDF worksheets", PDF_NOTE)
          + card("How it is checked", f"<p>Each version is tested with axe-core, at small sizes, with wider text spacing, and by keyboard alone. Such tests find only part of the possible barriers, and people who use a screen reader every day have not yet tested the site. Last checked: {CHECKED}.</p>")
          + card("If something does not work for you", f"<p>Please tell us, and say which page and which tool you use. Contact {DESIGNER}, or ask your instructor.</p>"))
    return text_page("Accessibility", "accessibility.html", "For everyone", "Accessibility", "Everyone in the course should be able to read, work, and check every problem here.", body)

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
    out = ["# Skill coverage\n\nEach week’s skills (from the UCSC catalog description and recent public course pages and syllabi) and where every skill is practiced: problem (p) and step.\n"]
    for w in DATA["weeks"]:
        out.append(f"\n## Week {w['week']}: {w['title']}\n\n| Skill | Practiced in |\n|---|---|\n")
        for i, s in enumerate(w["skills"]):
            out.append(f"| {s.replace('|', '/')} | {SKILL_MAP[w['week']][i]} |\n")
    return "".join(out)

# ----------------------------------------------------------------- main
def main():
    global DATA, VER
    DATA = workbook()
    slimmed = slim(DATA)
    (ROOT / "workbook.json").write_text(json.dumps(DATA, ensure_ascii=False, indent=1))
    (DIST / "assets/workbook.js").write_text("window.WORKBOOK=" + json.dumps(slimmed, ensure_ascii=False, separators=(",", ":")) + ";")
    VER = version(slimmed)
    weeks = [w["week"] for w in DATA["weeks"]]
    for j, w in enumerate(DATA["weeks"]):
        (DIST / f"week-{w['week']:02d}.html").write_text(week_page(w, weeks[j - 1] if j else None, weeks[j + 1] if j + 1 < len(weeks) else None))
    (DIST / "index.html").write_text(index_page())
    (DIST / "sources.html").write_text(sources_page())
    (DIST / "acknowledgements.html").write_text(ack_page())
    (DIST / "accessibility.html").write_text(accessibility_page())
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
