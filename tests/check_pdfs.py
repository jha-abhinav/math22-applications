#!/usr/bin/env python3
"""Read every worksheet PDF as a screen reader does, by its tags, and compare it with the course text.

For each file: the document says that it is tagged, in which language, and what its title is; everything painted on a page is
either tagged or marked as decoration; tags and page contents refer to each other; headings do not skip a level; tables have
header cells and equal rows; lists, links, figures, and formulas are complete; fonts can be read as text; and the text in tag
order, with formulas in words, holds the text of workbook.json in the order of the website. Needs pikepdf.

This covers the parts of PDF/UA-1 that a script of this size can judge. Where veraPDF is installed (the command verapdf, or
the path in the variable VERAPDF), its PDF/UA-1 validation runs as well.
"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

import pikepdf

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "workbook.json").read_text())
SPEECH = json.loads((ROOT / "source" / "speech.json").read_text())
PAINT = {"f", "F", "f*", "B", "B*", "b", "b*", "S", "s", "sh", "Do", "INLINE IMAGE", "Tj", "TJ", "'", '"'}
TAGS = {"Document", "Sect", "H1", "H2", "H3", "H4", "P", "L", "LI", "Lbl", "LBody", "Table", "TR", "TH", "TD", "Link", "Figure", "Formula", "Span"}
squeeze = lambda t: re.sub(r"[\s\-\u00ad\u2010]+", "", t).casefold()

def unicode_map(font):
    """What each character code of a font means, from its ToUnicode table."""
    cmap, table = font.ToUnicode.read_bytes().decode("latin-1"), {}
    text = lambda h: bytes.fromhex(h).decode("utf-16-be", "replace")
    for part in re.findall(r"beginbfchar(.*?)endbfchar", cmap, re.S):
        table.update({int(a, 16): text(b) for a, b in re.findall(r"<(\w+)>\s*<(\w+)>", part)})
    for part in re.findall(r"beginbfrange(.*?)endbfrange", cmap, re.S):
        for a, b, c in re.findall(r"<(\w+)>\s*<(\w+)>\s*<(\w+)>", part):
            table.update({n: text(f"{int(c, 16) + n - int(a, 16):0{len(c)}x}") for n in range(int(a, 16), int(b, 16) + 1)})
    return table

def read_page(page, complain):
    """The text of each piece of marked content, by its number; complains about anything painted outside of a mark."""
    fonts = {str(k): (unicode_map(f), 2 if f.Subtype == "/Type0" else 1) if "/ToUnicode" in f else complain(f"font {f.BaseFont} has no text") or ({}, 1)
             for k, f in page.Resources.get("/Font", {}).items()}
    pieces, open_, font, loose = {}, [], None, 0
    for ins in pikepdf.parse_content_stream(page):
        op = str(ins.operator)
        if op in ("BMC", "BDC"):
            props = ins.operands[1] if op == "BDC" else {}
            open_.append(int(props["/MCID"]) if isinstance(props, pikepdf.Dictionary) and "/MCID" in props else None)
            if open_[-1] is not None: pieces[open_[-1]] = ""
        elif op == "EMC": open_.pop()
        elif op == "Tf": font = fonts[str(ins.operands[0])]
        elif op in PAINT:
            loose += not open_
            now = next((m for m in reversed(open_) if m is not None), None)
            if op in ("Tj", "TJ") and now is not None:
                for s in (ins.operands[0] if op == "TJ" else [ins.operands[0]]):
                    if isinstance(s, pikepdf.String):
                        b = bytes(s); table, w = font
                        pieces[now] += "".join(table.get(int.from_bytes(b[i:i + w], "big"), "\ufffd") for i in range(0, len(b), w))
    if any("\ufffd" in t for t in pieces.values()): complain("characters without Unicode")
    if loose: complain(f"{loose} painted objects are neither tagged nor decoration")
    return pieces

def check(path, week, solutions):
    faults = []; complain = faults.append
    with pikepdf.open(path) as pdf:
        root = pdf.Root
        meta = pdf.open_metadata()
        if not (root.get("/MarkInfo", {}).get("/Marked") and root.get("/Lang") == "en-US" and root.ViewerPreferences.DisplayDocTitle and str(pdf.docinfo["/Title"]) == meta.get("dc:title")
                and week["title"] in meta["dc:title"] and meta.get("pdfuaid:part") == "1"): complain("title, language, or declaration missing")
        pages = {p.objgen: read_page(p, lambda m, k=n: complain(f"page {k}: {m}")) for n, p in enumerate(pdf.pages, 1)}
        used, linked, headings, words, counts = set(), set(), [], [], {}

        def visit(e, inside):
            tag = str(e.S)[1:]; counts[tag] = counts.get(tag, 0) + 1
            if tag not in TAGS: complain(f"unknown tag {tag}")
            if re.fullmatch(r"H\d", tag): headings.append(int(tag[1]))
            if tag in ("Figure", "Formula") and not str(e.get("/Alt", "")).strip(): complain(f"{tag} without words")
            if tag == "Figure" and "/BBox" not in e.get("/A", {}): complain("figure without its place on the page")
            kids = e.get("/K", []); kids = list(kids) if isinstance(kids, (pikepdf.Array, list)) else [kids]
            tags = [str(k.S)[1:] for k in kids if isinstance(k, pikepdf.Dictionary) and "/S" in k]
            need = {"L": {"LI"}, "LI": {"Lbl", "LBody"}, "Table": {"TR"}, "TR": {"TH", "TD"}}.get(tag)
            if need and (not tags or set(tags) - need or (tag == "LI" and tags != ["Lbl", "LBody"])): complain(f"{tag} holds {tags}")
            if tag == "Table":
                rows = [[c for c in k.K] for k in kids]
                if len({len(r) for r in rows}) != 1: complain("table with unequal rows")
                if not any(c.S == "/TH" for r in rows for c in r): complain("table without header cells")
            if tag == "TH" and e.get("/A", {}).get("/Scope") not in ("/Column", "/Row"): complain("header cell without a scope")
            said = str(e.Alt) if tag == "Formula" and "/Alt" in e else str(e.ActualText) if "/ActualText" in e else None
            if said is not None: words.append(f" {said} ")
            for k in kids:
                if isinstance(k, pikepdf.Dictionary) and "/S" in k:
                    visit(k, inside + [tag])
                elif isinstance(k, pikepdf.Dictionary) and k.get("/Type") == "/OBJR":
                    linked.add(k.Obj.objgen)
                    if tag != "Link" or not str(k.Obj.get("/Contents", "")): complain("link without a description")
                else:
                    page, n = (k.get("/Pg", e.get("/Pg")), int(k.MCID)) if isinstance(k, pikepdf.Dictionary) else (e.Pg, int(k))
                    if (page.objgen, n) in used: complain("content tagged twice")
                    used.add((page.objgen, n))
                    if n not in pages[page.objgen]: complain(f"{tag} refers to content that is not there")
                    elif said is None and tag != "Figure": words.append(pages[page.objgen][n])
            if tag in ("P", "H1", "H2", "H3", "H4", "LI", "TD", "TH"): words.append("\n")

        top = root.StructTreeRoot.K
        for e in (top if isinstance(top, pikepdf.Array) else [top]): visit(e, [])
        lost = {(p, n) for p, d in pages.items() for n in d} - used
        if lost: complain(f"{len(lost)} marked pieces are in no tag")
        links = {a.objgen for p in pdf.pages for a in p.get("/Annots", [])}
        if links - linked: complain(f"{len(links - linked)} links are in no tag")
        if len(pdf.open_outline().root) < len(week["problems"]): complain("outline missing")
        if headings[0] != 1 or headings.count(1) != 1 or any(b > a + 1 for a, b in zip(headings, headings[1:])): complain(f"headings skip a level: {headings}")

    # the text itself, in the order of the website
    read, at = squeeze("".join(words)), 0
    if "\ufffd" in read: complain("characters that cannot be read")
    spoken = lambda s, name="": squeeze(re.sub(r"\$([^$]+)\$", lambda m: SPEECH[m[1]], s).replace("*", "").replace("[[data]]", name))
    expected = [week["title"], week["overview"], *week["skills"], *week["formulas"]]
    names = re.compile(r"\[\[data\]\]")
    for p in week["problems"]:
        q_ = {q["id"]: q for q in p["questions"]}
        expected += [p["title"], p["context"], *p["modelSpec"]["data"], *p["modelSpec"]["assume"]]
        for s in p["steps"]:
            expected += [s["title"], s["scene"], s["algebra"]]
            for c in s["checks"]:
                q = q_[c]; expected += [q["prompt"], *(q.get("options") or []), *[f["lead"] for f in q.get("fields", [])]]
            if solutions: expected += s["worked"] + ([p["figure"]["caption"]] if s["picture"] else [])
        expected.append(p["closing"])
    for k in week["sources"]:
        s = DATA["sources"][k]; expected += [s["title"], s["note"], *s["headers"], *[c for r in s["rows"] for c in r]]
    for text in expected:
        for part in names.split(text):  # each site names its data in its own words
            want = spoken(part); k = read.find(want, at)
            if k < 0: complain(f"not read in order: {part[:70]!r}"); break
            at = k + len(want)
    return faults, counts

def main():
    total, bad, files = {}, 0, 0
    only = {int(n) for n in sys.argv[1:]}  # python3 tests/check_pdfs.py 2 5 checks just those weeks
    for w in DATA["weeks"]:
        for suffix in ("", "_solutions"):
            if only and w["week"] not in only: continue
            path = ROOT / "dist" / "downloads" / f"application_worksheet_week_{w['week']:02d}{suffix}.pdf"
            faults, counts = check(path, w, bool(suffix))
            for k, v in counts.items(): total[k] = total.get(k, 0) + v
            for f in faults[:8]: print(f"  ! {path.name}: {f}")
            bad += bool(faults); files += 1
    if bad: sys.exit(f"FAIL: {bad} PDFs have problems.")
    print(f"PASS: {files} tagged PDFs read in the order of the website: {total['Formula']} formulas and {total['Figure']} figures in words, {total['Table']} tables with header cells, {total['Link']} links.")

def validate():
    """The PDF/UA-1 validation of veraPDF, https://verapdf.org."""
    program = os.environ.get("VERAPDF") or shutil.which("verapdf")
    if not program:
        print("veraPDF is not installed, so its validation was not run.")
        return
    files = sorted((ROOT / "dist" / "downloads").glob("*.pdf"))
    out = subprocess.run([program, "-f", "ua1", "--format", "text", *map(str, files)], capture_output=True, text=True).stdout
    passed = len(re.findall(r"^PASS ", out, re.M))
    if passed != len(files):
        sys.exit(f"FAIL: veraPDF accepts {passed} of {len(files)} PDFs as PDF/UA-1.\n{out}")
    print(f"PASS: veraPDF accepts all {passed} PDFs as PDF/UA-1.")

if __name__ == "__main__":
    main()
    validate()
