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
from build import numeric, fmt  # noqa: E402

SPECIAL = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
           "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}

def tex(s):
    out = []
    for part in re.split(r"(\$[^$]+\$)", s):
        if part.startswith("$") and part.endswith("$") and len(part) > 1:
            out.append(part)
        else:
            out.append("".join(SPECIAL.get(c, c) for c in part))
    return "".join(out)

def items(xs, env="itemize"):
    return f"\\begin{{{env}}}\n" + "".join(f"\\item {tex(x)}\n" for x in xs) + f"\\end{{{env}}}\n"

def answer(q):
    if q["kind"] == "choice":
        return tex(q["options"][int(q["expected"])])
    if q["kind"] == "vector":
        return r"$\langle$" + ", ".join(fmt(numeric(e)).replace("−", "-") for e in q["expected"]) + r"$\rangle$ " + tex(q["units"])
    return fmt(numeric(q["expected"])).replace("−", "-") + " " + tex(q["units"])

PRE = r"""\documentclass[10.5pt]{article}
\usepackage[margin=2cm,top=1.7cm,bottom=2cm]{geometry}
\usepackage{fontspec}
\setmainfont{DejaVu Serif}[Scale=0.92]
\setsansfont{DejaVu Sans}[Scale=0.92]
\usepackage{amsmath,amssymb,graphicx,enumitem,booktabs,tabularx,xcolor,fancyhdr,microtype}
\usepackage[most]{tcolorbox}
\usepackage{xurl}\usepackage[hidelinks]{hyperref}
\definecolor{ink}{HTML}{173d38}\definecolor{teal}{HTML}{1d7165}\definecolor{accent}{HTML}{c55d40}\definecolor{light}{HTML}{e4eee6}
\setlist{leftmargin=1.4em,itemsep=1pt,topsep=2pt}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\setlength{\emergencystretch}{3em}
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}
\fancyfoot[L]{\footnotesize\sffamily Around the World in Several Variables · Math 22 · Week WEEKNO}\fancyfoot[R]{\footnotesize\sffamily\thepage}
\newtcolorbox{panel}[1]{colback=light,colframe=teal,boxrule=0.5pt,arc=2pt,left=5pt,right=5pt,top=3pt,bottom=3pt,title={\sffamily\small #1},coltitle=white,fonttitle=\bfseries,breakable}
\newtcolorbox{solbox}{colback=white,colframe=accent,boxrule=0.6pt,arc=2pt,left=5pt,right=5pt,breakable,title={\sffamily\small Solution},coltitle=white,colbacktitle=accent}
\begin{document}
"""

def week_tex(w, solutions):
    n = w["week"]
    t = PRE.replace("WEEKNO", str(n))
    t += (r"{\sffamily\small\color{teal} UCSC MATH 22 · APPLICATION WORKSHEET · WEEK " + f"{n:02d}" + (" · SOLUTIONS" if solutions else "") + r"}\par" + "\n"
          + r"{\LARGE\color{ink} " + tex(w["title"]) + r"}\par{\large\itshape " + tex(w["subtitle"]) + r"}\par\medskip" + "\n")
    t += r"\begin{panel}{The idea this week}" + tex(w["overview"]) + r"\end{panel}" + "\n"
    t += r"\begin{panel}{Skills this week}" + items(w["skills"]) + r"\end{panel}" + "\n"
    t += r"\begin{panel}{Key facts}" + items(w["formulas"]) + r"\end{panel}" + "\n"
    t += (r"\small Work on paper first. Check your final answers, hints, and full solutions online at\\ "
          r"\url{https://jha-abhinav.github.io/math22-applications/week-" + f"{n:02d}" + r".html}.\normalsize" + "\n")
    for i, p in enumerate(w["problems"], 1):
        t += r"\newpage" + "\n" + r"{\sffamily\small\color{teal} PROBLEM " + f"{i:02d}" + " · " + tex(p["region"]).upper() + " · " + tex(p["place"]) + r"}\par"
        t += r"{\Large\color{ink} " + tex(p["title"]) + r"}\par" + "\n" + tex(p["context"]) + "\n\n"
        ms = p["modelSpec"]
        t += (r"\begin{panel}{Building the model}\textbf{From the real world}" + items(ms["data"]) + r"\textbf{We assume}" + items(ms["assume"])
              + r"\textbf{So the model is}" + items(ms["model"]) + r"{\footnotesize Sources: " + tex("; ".join(SOURCES[k]["title"] for k in p["sources"])) + r"}\end{panel}" + "\n")
        t += (r"\begin{center}\includegraphics[width=0.86\linewidth,height=6.3cm,keepaspectratio]{" + str(PNG / (p["figure"]["file"] + ".png")) + r"}\\[-2pt]"
              + r"{\footnotesize\itshape " + tex(p["figure"]["caption"]) + r"}\end{center}" + "\n")
        t += r"\textbf{First, on paper.}" + items(p["work"], "enumerate")
        for q in p["questions"]:
            t += r"\par\smallskip\textbf{(" + q["label"] + r")} " + tex(q["prompt"]) + "\n"
            if q["kind"] == "choice":
                t += r"\begin{enumerate}[label=(\roman*)]" + "".join(r"\item " + tex(o) + "\n" for o in q["options"]) + r"\end{enumerate}" + "\n"
            if solutions:
                t += r"\par\hfill{\color{accent}\textbf{Answer:} " + answer(q) + r"}" + "\n"
            else:
                t += r"\par\vspace{2.2cm}\hfill Answer: \rule{4.5cm}{0.4pt}~" + tex(q["units"]) + "\n"
        t += r"\par\medskip\textbf{Think it through.} " + tex(p["reflection"]) + "\n"
        if solutions:
            t += (r"\begin{solbox}" + items(p["solution"], "enumerate") + r"\textbf{Discussion.} " + tex(p["discussionSolution"]) + r"\end{solbox}" + "\n")
        else:
            t += r"\par\vspace{2cm}" + "\n"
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
        for _ in range(2):
            r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", src.name], cwd=tmp, capture_output=True, text=True, timeout=300)
            if r.returncode:
                (HERE / "pdf_build_error.log").write_text(r.stdout[-6000:])
                return name, "LaTeX error (see source/pdf_build_error.log)"
        log = (Path(tmp) / f"{name}.log").read_text(errors="ignore")
        bad = [m for m in re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)", log) if float(m) > 1.0]
        missing = re.findall(r"Missing character: There is no (.) ", log)
        shutil.copy(Path(tmp) / f"{name}.pdf", OUT / f"{name}.pdf")
        problems = (f"{len(bad)} overfull boxes " if bad else "") + (f"missing glyphs {sorted(set(missing))}" if missing else "")
        return name, problems

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(w, s) for w in DATA["weeks"] for s in (False, True)]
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
