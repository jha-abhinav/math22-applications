#!/usr/bin/env python3
"""Build a tagged student worksheet PDF and a tagged solutions PDF for each week with LuaLaTeX.

Every heading, paragraph, list, table, link, figure, and formula gets a structure tag, so that a screen reader can follow
the page: figures carry their alt text, and formulas their words from source/speech.json (made by source/speak_math.mjs).
finish() then does what LaTeX leaves open. tests/check_pdfs.py checks the result.

Needs: LuaLaTeX with tagpdf, luaotfload, fontspec, tcolorbox, enumitem, booktabs, amsmath, graphicx; DejaVu fonts; pikepdf.
Fails on LaTeX errors and on overfull boxes wider than 1pt.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pikepdf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "dist" / "downloads"
PNG = HERE / "figures_png"
DATA = json.loads((ROOT / "workbook.json").read_text())
SOURCES = DATA["sources"]
SPEECH = json.loads((HERE / "speech.json").read_text())
sys.path.insert(0, str(HERE))
from build import data_name  # noqa: E402
from course import NUMBER, TITLE, REPO  # noqa: E402

SPECIAL = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
           "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}

def plain(s):
    return "".join(SPECIAL.get(c, c) for c in s)

def tex(s):
    """Text with $math$ and *emphasis*, for use inside a tagged block. A formula interrupts the block with its own tag."""
    out = []
    for part in re.split(r"(\$[^$]+\$)", s):
        if part.startswith("$") and part.endswith("$") and len(part) > 1:
            if part[1:-1] not in SPEECH:
                raise SystemExit(f"No words for {part}: run  node source/speak_math.mjs")
            out.append(r"\Formula{" + plain(SPEECH[part[1:-1]]) + "}{" + part + "}")
        else:
            assert part.count("*") % 2 == 0, f"emphasis around a formula cannot be tagged: {s}"
            out.append(re.sub(r"\*([^*]+)\*", r"\\textit{\1}", plain(part)))
    return "".join(out)

def bookmark(level, s):
    """An entry in the outline that PDF viewers show beside the page."""
    r_ = re.sub(r"\$([^$]+)\$", lambda m: SPEECH[m[1]], s)
    return r"\pdfbookmark[" + str(level) + "]{" + plain(r_) + "}{ANCHOR}"

def block(tag, body, before="", keys=""):
    """One tagged element. The braces keep the font commands of `before` inside it."""
    return "{" + before + r"\Open[" + keys + "]{" + tag + "}" + body + r"\Close\par}" + "\n"

def paragraph(s, before=""):
    return block("P", tex(s), before)

def group(tag, body):
    return r"\tagstructbegin{tag=" + tag + "}" + body + r"\tagstructend " + "\n"

def item_list(bodies, label=r"\textbullet", said=""):
    """A list of tagged items, laid out with a hanging indent. `said` is read instead of a label that is only a drawing."""
    keys = f"actualtext={{{said}}}" if said else ""
    items = "".join(
        r"\par\noindent\hangindent=1.4em\hangafter=1 \makebox[1.4em][l]{\tagstructbegin{tag=LI}\Open[" + keys + "]{Lbl}" + label + r"\Close}"
        + r"\Open{LBody}" + tex(b) + r"\Close\tagstructend" + "\n" for b in bodies)
    return group("L", r"\par\begingroup\setlength{\parskip}{1pt}" + items + r"\par\endgroup")

def panel(kind, level, title, body):
    """A box whose title is a tagged heading. The title is set first, because the box itself is drawn after its contents."""
    return (r"\par\sbox\boxtitle{\sffamily\small\bfseries\color{white}\Open{" + level + "}" + tex(title) + r"\Close}\begin{" + kind + "}" + body + r"\end{" + kind + "}\n")

# LaTeX names the large brackets, roots, and operators of its math font by size, so their Unicode characters are listed here
BIG = {"paren": "0028 0029", "bracket": "005B 005D", "brace": "007B 007D", "angbracket": "27E8 27E9", "floor": "230A 230B", "ceiling": "2308 2309"}
SIGNS = {"summation": "2211", "product": "220F", "integral": "222B", "union": "222A", "intersection": "2229"}
GLYPHS = "".join(
    [rf"\pdfglyphtounicode{{{name}{side}{size}}}{{{code}}}" for name, codes in BIG.items() for side, code in zip(("left", "right"), codes.split()) for size in ("big", "Big", "bigg", "Bigg")]
    + [rf"\pdfglyphtounicode{{{name}{size}}}{{{code}}}" for name, code in SIGNS.items() for size in ("text", "display")]
    + [rf"\pdfglyphtounicode{{{name}}}{{{code}}}" for name, code in [("radical" + size, "221A") for size in ("big", "Big", "bigg", "Bigg", "bt", "vertex", "tp")] + [("vextendsingle", "007C"), ("vextenddouble", "2016")]])

PRE = r"""\DocumentMetadata{lang=en-US,pdfversion=1.7,testphase=phase-I}
\documentclass[10.5pt]{article}
\usepackage[margin=2cm,top=1.7cm,bottom=2cm]{geometry}
\usepackage{fontspec}
\setmainfont{DejaVu Serif}[Scale=0.92]
\setsansfont{DejaVu Sans}[Scale=0.92]
\usepackage{amsmath,amssymb,graphicx,enumitem,booktabs,array,xcolor,fancyhdr,microtype,needspace}
\usepackage[most]{tcolorbox}
\usepackage{xurl}\usepackage[hidelinks,pdfdisplaydoctitle,bookmarksopenlevel=0,bookmarksopen,pdftitle={PDFTITLE}]{hyperref}
\tagpdfsetup{interwordspace=true,newattribute={column}{/O /Table /Scope /Column},newattribute={row}{/O /Table /Scope /Row}}
\tagpdfsetup{para/tagging=false,table/tagging=false}
\ExplSyntaxOn
\socket_if_exist:nT { tagsupport/math/inline/begin }
 {
   \clist_map_inline:nn { inline/begin, inline/end, inline/formula/begin, inline/formula/end, display/begin, display/end, display/formula/begin, display/formula/end, display/tag/begin, display/tag/end }
     { \AssignTaggingSocketPlug {math/#1}{noop} }
 }
\ExplSyntaxOff
\newcommand\Open[2][]{\tagstructbegin{tag=#2,#1}\tagmcbegin{tag=#2}}
\newcommand\Close{\tagmcend\tagstructend}
\newcommand\Formula[2]{\tagmcend\Open[alt={#1}]{Formula}#2\Close\tagmcbegin{tag=Span}}
\newcommand\Blank[1]{\tagmcend\Open[actualtext={blank}]{Span}\underline{\hspace{#1}}\Close\tagmcbegin{tag=Span}}
\protected\def\pdfglyphtounicode{\pdfextension glyphtounicode }\input{glyphtounicode}GLYPHS\pdfvariable gentounicode=1  % the math fonts as text
\pdfvariable omitcidset=1  % LuaTeX fills this optional font table with other characters than the font holds
\newsavebox\boxtitle
\definecolor{ink}{HTML}{173d38}\definecolor{teal}{HTML}{1d7165}\definecolor{accent}{HTML}{a3431f}\definecolor{light}{HTML}{e4eee6}
\setlist{leftmargin=1.4em,itemsep=1pt,topsep=2pt}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\emergencystretch}{3em}
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}
\fancyfoot[L]{\footnotesize\sffamily TITLE · Math NUMBER · Week WEEKNO}\fancyfoot[R]{\footnotesize\sffamily\thepage}
\newtcolorbox{panel}{colback=light,colframe=teal,boxrule=0.5pt,arc=2pt,left=5pt,right=5pt,top=3pt,bottom=3pt,title={\usebox\boxtitle},breakable}
\newtcolorbox{solbox}{colback=white,colframe=accent,boxrule=0.6pt,arc=2pt,left=5pt,right=5pt,breakable,title={\usebox\boxtitle},colbacktitle=accent}
\begin{document}
"""

def table_row(cells):
    """cells: (tag, scope, TeX) triples; a multicolumn is given as (tag, scope, TeX, wrapper)."""
    out = []
    for k, (tag, scope, body, *wrap) in enumerate(cells):
        keys = f"attribute-class={scope}" if scope else ""
        cell = (r"\tagstructbegin{tag=TR}" if k == 0 else "") + r"\Open[" + keys + "]{" + tag + "}" + body + r"\Close" + (r"\tagstructend" if k == len(cells) - 1 else "")
        out.append(wrap[0] % cell if wrap else cell)
    return " & ".join(out) + r"\\"

def matrix_blank(q):
    """An empty matrix to fill in, with the row and column names of the website."""
    rows, cols, bar = q["rows"], q["cols"], q["bar"]
    m, n = len(q["expected"]), len(q["expected"][0]); bar = n if bar is None else bar
    spec = ("r" if rows else "") + "|" + "c|" * (bar - 1) + "c" + ("||" + "|".join("c" * (n - bar)) if bar < n else "") + "|"
    box = r"\rule[-0.32cm]{0pt}{0.95cm}\hspace*{1.15cm}"
    table = r"\begin{tabular}{" + spec + "}"
    if not rows and not cols:  # nothing to name the entries by, so it is read as a phrase and not as a table
        table += (" & ".join([box] * n) + r"\\\hline" + "\n") * m + r"\end{tabular}"
        return r"\par\smallskip" + block("P", table, r"\small ", f"actualtext={{An empty matrix with {m} rows and {n} columns to fill in}}")
    if cols:
        lead = [("TD", "", "")] if rows else []
        table += table_row(lead + [("TH", "column", tex(c), r"\multicolumn{1}{c}{%s}") for c in cols]) + r"\hline" + "\n"
    for i in range(m):
        table += table_row(([("TH", "row", tex(rows[i]))] if rows else []) + [("TD", "", box)] * n) + r"\hline" + "\n"
    return r"\par\smallskip{\small " + group("Table", table + r"\end{tabular}") + r"\par}" + "\n"

def blank(q):
    if q["kind"] == "choice":
        return item_list(q["options"], r"$\square$", "choice")
    if q["kind"] == "matrix":
        return matrix_blank(q)
    sep = r"\par\medskip " if any("at" in f for f in q["fields"]) else r"\hspace{2em} "  # formulas get a line each
    return r"\par\smallskip{\raggedright " + sep.join(
        r"\mbox{\Open{P}" + tex(f["lead"]) + r"~\Blank{" + ("6cm" if "at" in f else "2.6cm") + "}~" + tex(f["units"]) + r"\Close}" for f in q["fields"]) + r"\par}" + "\n"

def picture(p):
    f = p["figure"]
    return (r"\par\begingroup\centering\Open[alt={" + plain(f["alt"]) + r"}]{Figure}\includegraphics[tagging-setup={off},width=0.86\linewidth,height=6.3cm,keepaspectratio]{" + f["file"] + r".png}\Close\\[-2pt]"
            + r"{\footnotesize\itshape\Open{P}" + tex(f["caption"]) + r"\Close}\par\endgroup" + "\n")

def step_tex(p, s):
    if not s["algebra"]:
        return paragraph(s["scene"])
    return "".join(block("P", r"\textbf{\color{teal}" + tex(v) + ".} " + tex(t)) for v, t in zip(p["views"], (s["scene"], s["algebra"])))

def steps_tex(p, solutions):
    """The same order as the website: paragraph, room to work, boxes for the result; then the step worked out (solutions only)."""
    ms, checks = p["modelSpec"], {q["id"]: q for q in p["questions"]}
    t = panel("panel", "H3", "What we start from", block("H4", tex(data_name(p).capitalize()), r"\bfseries ") + item_list(ms["data"])
              + block("H4", "Assumptions", r"\bfseries ") + item_list(ms["assume"])
              + paragraph("Sources: " + "; ".join(SOURCES[k]["title"] for k in p["sources"]), r"\footnotesize "))
    for i, s in enumerate(p["steps"], 1):
        t += (r"\par\bigskip\needspace{7cm}" + bookmark(1, f"Step {i}: {s['title']}") + block("H3", r"{\sffamily\small\color{teal}STEP " + str(i) + r"}~\hspace{0.7em}\large\color{ink}" + tex(s["title"])) + r"\smallskip "
              + step_tex(p, s))
        if not solutions:
            t += r"\par\vspace{" + str(s["space"]) + "cm}\n"
        for c in s["checks"]:
            q = checks[c]
            t += r"\par\smallskip\needspace{2.5cm}" + block("P", (f"({q['label']}) " if q["label"] else "") + tex(q["prompt"]), r"\bfseries ") + blank(q)
        if solutions:
            t += panel("solbox", "H4", "Solution", "".join(paragraph(x) for x in s["worked"])) + (picture(p) if s["picture"] else "")
    t += r"\par\bigskip" + block("H3", "What you have found", r"\large\color{ink}") + r"\smallskip " + paragraph(p["closing"])
    return t.replace("[[data]]", data_name(p))

def week_tex(w, solutions):
    n = w["week"]
    kicker, big = r"\sffamily\small\color{teal}", r"\Large\color{ink}"
    t = PRE.replace("GLYPHS", GLYPHS).replace("TITLE · Math NUMBER · Week WEEKNO", f"{TITLE} · Math {NUMBER} · Week {n}").replace("PDFTITLE", f"Math {NUMBER}, Week {n}: {plain(w['title'])}" + (" (solutions)" if solutions else ""))
    t += (block("P", f"UCSC MATH {NUMBER} · APPLICATION WORKSHEET · WEEK {n:02d}" + (" · SOLUTIONS" if solutions else ""), kicker)
          + block("H1", tex(w["title"]), r"\LARGE\color{ink}") + paragraph(w["subtitle"], r"\large\itshape ") + r"\medskip" + "\n")
    t += panel("panel", "H2", "The idea this week", paragraph(w["overview"]))
    t += panel("panel", "H2", "Skills this week", item_list(w["skills"]))
    t += panel("panel", "H2", "Key facts", item_list(w["formulas"]))
    t += block("P", r"Work each step on paper, then check it online at\\ \url{https://jha-abhinav.github.io/" + f"{REPO}/week-{n:02d}" + ".html}.", r"\small ")
    for i, p in enumerate(w["problems"], 1):
        t += r"\newpage" + "\n" + bookmark(0, f"Problem {i}: {p['title']}") + group("Sect", block("P", f"PROBLEM {i:02d} · {tex(p['region']).upper()} · {tex(p['place'])}", kicker) + block("H2", tex(p["title"]), big)
                                        + paragraph(p["context"]) + steps_tex(p, solutions))
    if not solutions:
        t += r"\newpage" + bookmark(0, "Pictures to compare with") + block("H2", "Pictures to compare with", big) + paragraph("Turn here only after the step named with each picture.", r"\small ")
        for i, p in enumerate(w["problems"], 1):
            for j, s in enumerate(p["steps"], 1):
                if s["picture"]:
                    t += r"\par\medskip\needspace{8.5cm}" + block("H3", f"Problem {i}, after Step {j}", r"\bfseries ") + picture(p)
    t += r"\newpage" + bookmark(0, "Where the numbers come from") + block("H2", "Where the numbers come from", big) + r"\small" + "\n"
    for k in w["sources"]:
        s = SOURCES[k]
        assert len(s["headers"]) == 2, s["title"]
        t += (r"\par\medskip" + block("H3", tex(s["title"]), r"\bfseries ") + block("P", r"\url{" + s["url"].replace("%", r"\%").replace("#", r"\#") + "}", r"\footnotesize ")
              + paragraph(s["note"]) + r"\smallskip"
              + group("Table", r"\begin{tabular}{@{}>{\raggedright\arraybackslash}p{0.34\linewidth}>{\raggedright\arraybackslash}p{\dimexpr0.66\linewidth-2\tabcolsep}@{}}\toprule "
                      + table_row([("TH", "column", r"\bfseries " + tex(h)) for h in s["headers"]]) + r"\midrule" + "\n"
                      + "\n".join(table_row([("TH", "row", tex(r[0])), ("TD", "", tex(r[1]))]) for r in s["rows"]) + r"\bottomrule\end{tabular}"))
    count = iter(range(1, 1000))
    return re.sub(r"\{ANCHOR\}", lambda m: f"{{mark{next(count)}}}", t) + r"\end{document}" + "\n"

PAINT = {"f", "F", "f*", "B", "B*", "b", "b*", "S", "s", "n", "sh", "Do", "INLINE IMAGE", "Tj", "TJ", "'", '"'}
PATH = {"m", "l", "c", "v", "y", "h", "re", "W", "W*"}

def finish(path):
    """What LaTeX leaves open: mark lines and box backgrounds as decoration, describe links, place figures, declare PDF/UA."""
    with pikepdf.open(path, allow_overwriting_input=True) as pdf:
        boxes = {}
        for page in pdf.pages:
            out, depth, waiting, ctm, stack, mcid = [], 0, [], pikepdf.Matrix(), [], None
            for ins in pikepdf.parse_content_stream(page):
                op = str(ins.operator)
                if op == "q": stack.append(ctm)
                elif op == "Q": ctm = stack.pop()
                elif op == "cm": ctm = pikepdf.Matrix(*map(float, ins.operands)) @ ctm
                elif op in ("BMC", "BDC"):
                    depth += 1
                    if op == "BDC" and isinstance(ins.operands[1], pikepdf.Dictionary) and "/MCID" in ins.operands[1]: mcid = int(ins.operands[1].MCID)
                elif op == "EMC": depth -= 1; mcid = None
                if op == "Do" and mcid is not None:
                    r = ctm.transform(pikepdf.Rectangle(0, 0, 1, 1))
                    boxes[page.objgen, mcid] = r.llx, r.lly, r.urx, r.ury
                if depth or op == "EMC":
                    out.append(ins)
                elif op in PATH:
                    waiting.append(ins)
                elif op in PAINT:
                    out += [pikepdf.ContentStreamInstruction([pikepdf.Name.Artifact], pikepdf.Operator("BMC")), *waiting, ins,
                            pikepdf.ContentStreamInstruction([], pikepdf.Operator("EMC"))]
                    waiting = []
                else:
                    out.append(ins)
            assert not waiting and depth == 0, path
            page.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
            page.Tabs = pikepdf.Name.S
            for a in page.get("/Annots", []):
                if a.Subtype == "/Link" and "/A" in a and "/URI" in a.A:
                    a.Contents = pikepdf.String("Link to " + str(a.A.URI))
        def place(e):
            if e.get("/S") == "/TH" and "/C" in e:  # the scope itself, for readers that do not look up attribute classes
                e.A = pikepdf.Dictionary(O=pikepdf.Name.Table, Scope=pikepdf.Name.Column if "column" in str(e.C) else pikepdf.Name.Row)
                del e["/C"]
            kids = e.get("/K")
            for k in (kids if isinstance(kids, pikepdf.Array) else [kids]):
                if e.get("/S") == "/Figure" and isinstance(k, pikepdf.Dictionary) and k.get("/Type") == "/MCR" and (k.Pg.objgen, int(k.MCID)) in boxes:
                    e.A = pikepdf.Dictionary(O=pikepdf.Name.Layout, Placement=pikepdf.Name.Block, BBox=pikepdf.Array([round(float(v), 2) for v in boxes[k.Pg.objgen, int(k.MCID)]]))
                elif isinstance(k, pikepdf.Dictionary) and "/S" in k:
                    place(k)
        tree = pdf.Root.StructTreeRoot
        place(tree)
        # an address that breaks across lines has one link area on each line, but LaTeX puts only one of them into the tag
        parents = pikepdf.NumberTree(tree.ParentTree); key = max(parents) + 1
        links = [e for e in pdf.objects if isinstance(e, pikepdf.Dictionary) and e.get("/S") == "/Link" and "/K" in e]
        area = lambda k: isinstance(k, pikepdf.Dictionary) and k.get("/Type") == "/OBJR"
        tagged = {k.Obj.objgen: e for e in links for k in e.K if area(k)}
        for page in pdf.pages:
            last = None
            for a in page.get("/Annots", []):
                if a.objgen in tagged:
                    last = a
                elif last is not None and a.A.URI == last.A.URI:
                    e = tagged[last.objgen]
                    e.K.append(pikepdf.Dictionary(Type=pikepdf.Name.OBJR, Obj=a, Pg=page.obj))
                    a.StructParent = key; parents[key] = e; key += 1
        tree.ParentTreeNextKey = key
        title = str(pdf.docinfo["/Title"])
        with pdf.open_metadata(set_pikepdf_as_editor=False) as meta:
            meta["pdfuaid:part"] = "1"; meta["dc:title"] = title; meta["dc:language"] = ["en-US"]
        pdf.save(path, object_stream_mode=pikepdf.ObjectStreamMode.generate)

def compile_one(args):
    w, solutions = args
    name = f"application_worksheet_week_{w['week']:02d}" + ("_solutions" if solutions else "")
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / f"{name}.tex"; src.write_text(week_tex(w, solutions))
        for p in w["problems"]:  # beside the .tex file, so that no absolute path ends up in it
            shutil.copy(PNG / (p["figure"]["file"] + ".png"), tmp)
        for _ in range(4):  # until the page references of the tags have settled
            r = subprocess.run(["lualatex", "-interaction=nonstopmode", "-halt-on-error", src.name], cwd=tmp, capture_output=True, text=True, timeout=600)
            if r.returncode:
                (HERE / "pdf_build_error.log").write_text(r.stdout[-6000:])
                return name, "LaTeX error (see source/pdf_build_error.log)"
            log = (Path(tmp) / f"{name}.log").read_text(errors="ignore")
            if "Rerun" not in log:
                break
        lines = src.read_text().split("\n")
        bad = [lines[int(n) - 1][:90] for w_, n in re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)[^\n]*?lines? (\d+)", log) if float(w_) > 1.0]
        missing = re.findall(r"Missing character: There is no (.) ", log)
        finish(Path(tmp) / f"{name}.pdf")
        shutil.copy(Path(tmp) / f"{name}.pdf", OUT / f"{name}.pdf")
        problems = (f"overfull: {bad} " if bad else "") + (f"missing glyphs {sorted(set(missing))}" if missing else "")
        return name, problems

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    only = {int(n) for n in sys.argv[1:]}  # python3 source/build_pdfs.py 2 5 builds just those weeks
    jobs = [(w, s) for w in DATA["weeks"] if not only or w["week"] in only for s in (False, True)]
    with ThreadPoolExecutor(max_workers=os.cpu_count()) as ex:
        results = list(ex.map(compile_one, jobs))
    fails = [(n, p) for n, p in results if p]
    for n, p in fails:
        print("PROBLEM", n, p)
    if fails:
        sys.exit(1)
    print(f"PASS: built {len(results)} tagged PDFs without LaTeX errors, overfull boxes, or missing glyphs.")

if __name__ == "__main__":
    main()
