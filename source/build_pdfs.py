#!/usr/bin/env python3
"""Build a student worksheet PDF and a solutions PDF for each week with XeLaTeX.

Needs: xelatex with fontspec, tcolorbox, enumitem, booktabs, amsmath, graphicx; DejaVu fonts.
Fails on LaTeX errors and on overfull boxes wider than 1pt.
"""
import json, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "dist" / "downloads"
PNG = HERE / "figures_png"
DATA = json.loads((ROOT / "workbook.json").read_text())
SOURCES = DATA["sources"]
sys.path.insert(0, str(HERE))
from build import data_name  # noqa: E402
from course import NUMBER, TITLE, REPO  # noqa: E402

SPECIAL = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
           "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}

def tex(s):
    out = []
    for part in re.split(r"(\$[^$]+\$)", s):
        if part.startswith("$") and part.endswith("$") and len(part) > 1:
            out.append(part)
        else:
            out.append("".join(SPECIAL.get(c, c) for c in part))
            out[-1] = re.sub(r"\*([^*]+)\*", r"\\emph{\1}", out[-1])
    return "".join(out)

def items(xs, env="itemize"):
    return f"\\begin{{{env}}}\n" + "".join(f"\\item {tex(x)}\n" for x in xs) + f"\\end{{{env}}}\n"

PRE = r"""\documentclass[10.5pt]{article}
\usepackage[margin=2cm,top=1.7cm,bottom=2cm]{geometry}
\usepackage{fontspec}
\setmainfont{DejaVu Serif}[Scale=0.92]
\setsansfont{DejaVu Sans}[Scale=0.92]
\usepackage{amsmath,amssymb,graphicx,enumitem,booktabs,tabularx,xcolor,fancyhdr,microtype,needspace}
\usepackage[most]{tcolorbox}
\usepackage{xurl}\usepackage[hidelinks,pdflang=en-US,pdfdisplaydoctitle,pdftitle={PDFTITLE}]{hyperref}
\definecolor{ink}{HTML}{173d38}\definecolor{teal}{HTML}{1d7165}\definecolor{accent}{HTML}{a3431f}\definecolor{light}{HTML}{e4eee6}
\setlist{leftmargin=1.4em,itemsep=1pt,topsep=2pt}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\emergencystretch}{3em}
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}
\fancyfoot[L]{\footnotesize\sffamily TITLE · Math NUMBER · Week WEEKNO}\fancyfoot[R]{\footnotesize\sffamily\thepage}
\newtcolorbox{panel}[1]{colback=light,colframe=teal,boxrule=0.5pt,arc=2pt,left=5pt,right=5pt,top=3pt,bottom=3pt,title={\sffamily\small #1},coltitle=white,fonttitle=\bfseries,breakable}
\newtcolorbox{solbox}{colback=white,colframe=accent,boxrule=0.6pt,arc=2pt,left=5pt,right=5pt,breakable,title={\sffamily\small Solution},coltitle=white,colbacktitle=accent}
\begin{document}
"""

BLANK = r"\underline{\hspace{2.6cm}}"

def matrix_blank(q):
    """An empty matrix to fill in, with the row and column names of the website."""
    rows, cols, bar = q["rows"], q["cols"], q["bar"]
    n = len(q["expected"][0]); bar = n if bar is None else bar
    spec = ("r" if rows else "") + "|" + "c|" * (bar - 1) + "c" + ("||" + "|".join("c" * (n - bar)) if bar < n else "") + "|"
    box = r"\rule[-0.32cm]{0pt}{0.95cm}\hspace*{1.15cm}"
    t = r"\par\smallskip{\small\begin{tabular}{" + spec + "}"
    if cols:
        lead = [""] if rows else []
        t += " & ".join(lead + [r"\multicolumn{1}{c}{" + tex(c) + "}" for c in cols]) + r"\\\hline" + "\n"
    for i in range(len(q["expected"])):
        t += " & ".join(([tex(rows[i])] if rows else []) + [box] * n) + r"\\\hline" + "\n"
    return t + r"\end{tabular}}\par" + "\n"

def blank(q):
    if q["kind"] == "choice":
        return r"\begin{itemize}[label=$\square$]" + "".join(r"\item " + tex(o) + "\n" for o in q["options"]) + r"\end{itemize}" + "\n"
    if q["kind"] == "matrix":
        return matrix_blank(q)
    sep = r"\par\medskip " if any("at" in f for f in q["fields"]) else r"\hspace{2em} "  # formulas get a line each
    return r"\par\smallskip{\raggedright " + sep.join(r"\mbox{" + tex(f["lead"]) + "~" + (r"\underline{\hspace{6cm}}" if "at" in f else BLANK) + "~" + tex(f["units"]) + "}" for f in q["fields"]) + r"\par}" + "\n"

def picture(p):
    return (r"\begin{center}\includegraphics[width=0.86\linewidth,height=6.3cm,keepaspectratio]{" + p["figure"]["file"] + ".png" + r"}\\[-2pt]"
            + r"{\footnotesize\itshape " + tex(p["figure"]["caption"]) + r"}\end{center}" + "\n")

def step_tex(p, s):
    if not s["algebra"]:
        return tex(s["scene"])
    return r"\par ".join(r"\textbf{\color{teal}" + tex(v) + ".} " + tex(t) for v, t in zip(p["views"], (s["scene"], s["algebra"])))

def steps_tex(p, solutions):
    """The same order as the website: paragraph, room to work, boxes for the result; then the step worked out (solutions only)."""
    ms, checks = p["modelSpec"], {q["id"]: q for q in p["questions"]}
    t = (r"\begin{panel}{What we start from}\textbf{" + tex(data_name(p).capitalize()) + "}" + items(ms["data"]) + r"\textbf{Assumptions}" + items(ms["assume"])
         + r"{\footnotesize Sources: " + tex("; ".join(SOURCES[k]["title"] for k in p["sources"])) + r"}\end{panel}" + "\n")
    for i, s in enumerate(p["steps"], 1):
        t += r"\par\bigskip\needspace{7cm}{\sffamily\small\color{teal} STEP " + str(i) + r"}\quad{\large\color{ink} " + tex(s["title"]) + r"}\par\smallskip " + step_tex(p, s) + "\n"
        if not solutions:
            t += r"\par\vspace{" + str(s["space"]) + "cm}\n"
        for c in s["checks"]:
            q = checks[c]
            t += r"\par\smallskip\needspace{2.5cm}\textbf{" + (f"({q['label']}) " if q["label"] else "") + tex(q["prompt"]) + "}" + blank(q)
        if solutions:
            t += r"\begin{solbox}" + r"\par ".join(tex(x) for x in s["worked"]) + r"\end{solbox}" + "\n" + (picture(p) if s["picture"] else "")
    t += r"\par\bigskip{\large\color{ink} What you have found}\par\smallskip " + tex(p["closing"]) + "\n"
    return t.replace("[[data]]", data_name(p))

def week_tex(w, solutions):
    n = w["week"]
    t = PRE.replace("TITLE · Math NUMBER · Week WEEKNO", f"{TITLE} · Math {NUMBER} · Week {n}").replace("PDFTITLE", f"Math {NUMBER}, Week {n}: {tex(w['title'])}" + (" (solutions)" if solutions else ""))
    t += (r"{\sffamily\small\color{teal} UCSC MATH " + f"{NUMBER} · APPLICATION WORKSHEET · WEEK {n:02d}" + (" · SOLUTIONS" if solutions else "") + r"}\par" + "\n"
          + r"{\LARGE\color{ink} " + tex(w["title"]) + r"}\par{\large\itshape " + tex(w["subtitle"]) + r"}\par\medskip" + "\n")
    t += r"\begin{panel}{The idea this week}" + tex(w["overview"]) + r"\end{panel}" + "\n"
    t += r"\begin{panel}{Skills this week}" + items(w["skills"]) + r"\end{panel}" + "\n"
    t += r"\begin{panel}{Key facts}" + items(w["formulas"]) + r"\end{panel}" + "\n"
    t += (r"\small Work each step on paper, then check it online at\\ "
          r"\url{https://jha-abhinav.github.io/" + f"{REPO}/week-{n:02d}" + r".html}.\normalsize" + "\n")
    for i, p in enumerate(w["problems"], 1):
        t += r"\newpage" + "\n" + r"{\sffamily\small\color{teal} PROBLEM " + f"{i:02d}" + " · " + tex(p["region"]).upper() + " · " + tex(p["place"]) + r"}\par"
        t += r"{\Large\color{ink} " + tex(p["title"]) + r"}\par" + "\n" + tex(p["context"]) + "\n\n"
        t += steps_tex(p, solutions)
    if not solutions:
        t += r"\newpage{\Large\color{ink} Pictures to compare with}\par\small Turn here only after the step named with each picture.\normalsize" + "\n"
        for i, p in enumerate(w["problems"], 1):
            for j, s in enumerate(p["steps"], 1):
                if s["picture"]:
                    t += r"\par\medskip\needspace{8.5cm}\textbf{Problem " + str(i) + ", after Step " + str(j) + "}" + picture(p)
    t += r"\newpage{\Large\color{ink} Where the numbers come from}\par\small" + "\n"
    for k in w["sources"]:
        s = SOURCES[k]
        t += (r"\par\medskip\textbf{" + tex(s["title"]) + r"}\\{\footnotesize\url{" + s["url"].replace("%", r"\%").replace("#", r"\#") + r"}}\\" + tex(s["note"]) + "\n"
              + r"\par\smallskip\begin{tabularx}{\linewidth}{@{}>{\raggedright\arraybackslash}p{0.34\linewidth}>{\raggedright\arraybackslash}X@{}}\toprule "
              + " & ".join(r"\textbf{" + tex(h) + "}" for h in s["headers"]) + r"\\\midrule" + "\n"
              + "".join(" & ".join(tex(c) for c in r) + r"\\" + "\n" for r in s["rows"]) + r"\bottomrule\end{tabularx}" + "\n")
    return t + r"\end{document}" + "\n"

def compile_one(args):
    w, solutions = args
    name = f"application_worksheet_week_{w['week']:02d}" + ("_solutions" if solutions else "")
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / f"{name}.tex"; src.write_text(week_tex(w, solutions))
        for p in w["problems"]:  # beside the .tex file, so that no absolute path ends up in it
            shutil.copy(PNG / (p["figure"]["file"] + ".png"), tmp)
        for _ in range(2):
            r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", src.name], cwd=tmp, capture_output=True, text=True, timeout=300)
            if r.returncode:
                (HERE / "pdf_build_error.log").write_text(r.stdout[-6000:])
                return name, "LaTeX error (see source/pdf_build_error.log)"
        log = (Path(tmp) / f"{name}.log").read_text(errors="ignore")
        lines = src.read_text().split("\n")
        bad = [lines[int(n) - 1][:90] for w_, n in re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)[^\n]*?lines? (\d+)", log) if float(w_) > 1.0]
        missing = re.findall(r"Missing character: There is no (.) ", log)
        shutil.copy(Path(tmp) / f"{name}.pdf", OUT / f"{name}.pdf")
        problems = (f"overfull: {bad} " if bad else "") + (f"missing glyphs {sorted(set(missing))}" if missing else "")
        return name, problems

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    only = {int(n) for n in sys.argv[1:]}  # python3 source/build_pdfs.py 2 5 builds just those weeks
    jobs = [(w, s) for w in DATA["weeks"] if not only or w["week"] in only for s in (False, True)]
    with ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(compile_one, jobs))
    fails = [(n, p) for n, p in results if p]
    for n, p in fails:
        print("PROBLEM", n, p)
    if fails:
        sys.exit(1)
    print(f"PASS: built {len(results)} PDFs without LaTeX errors, overfull boxes, or missing glyphs.")

if __name__ == "__main__":
    main()
