#!/usr/bin/env python3
"""Recompute the arithmetic printed in every problem.

In a chain such as $x\\approx2.4(3.1)/0.82\\approx9.07$, each side that holds only numbers is computed, and each side must
agree with the one before it as closely as the printed digits allow. The script reads workbook.json and reports what it
could not read with --skipped. The answers themselves are derived in source/validate_math.py.
"""
import json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEG = math.pi / 180
NAMES = {"pi": math.pi, "sqrt": math.sqrt, "ln": math.log, "log10": math.log10, "exp": math.exp, "abs": abs, "sin": math.sin, "cos": math.cos, "tan": math.tan,
         "asin": math.asin, "acos": math.acos, "atan": math.atan, "e": math.e}

def python(t):
    """TeX arithmetic as a Python expression, or None if it holds a letter, a comma, or a word."""
    t = re.sub(r"(?<=\d)\{,\}(?=\d)", "", t)
    t = re.sub(r"\\(?:left|right|big|Big|bigl|bigr|Bigl|Bigr|,|;|!|quad|displaystyle)(?![a-zA-Z])|\\ ", " ", t)
    t = t.replace("−", "-").replace("\\cdot", "*").replace("\\times", "*").replace("\\%", "%")
    for _ in range(6):
        t = re.sub(r"\\[td]?frac\s*(\d)\s*(\d)", r"((\1)/(\2))", t)
        t = re.sub(r"\\[td]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"((\1)/(\2))", t)
        t = re.sub(r"\\[td]?frac\s*(\d)\s*\{([^{}]*)\}", r"((\1)/(\2))", t)
        t = re.sub(r"\\sqrt\s*\{([^{}]*)\}", r" sqrt(\1)", t)
        t = re.sub(r"\^\s*\{([^{}]*)\}", r"^(\1)", t)
    t = re.sub(r"\\sqrt\s*(\d)", r" sqrt(\1)", t)
    t = re.sub(r"\\(sin|cos|tan)\s*\^\s*2\s*(\([^()]*\)|[\d.]+)(\^\\circ)?", r"(\1(\2\3))^2", t)
    t = re.sub(r"\\(sin|cos|tan|ln)\s*(-?[\d.]+(?:\^\\circ)?)", r" \1(\2)", t)
    t = re.sub(r"\\arc(sin|cos|tan)", r" a\1", t)
    t = re.sub(r"\\log_\{?10\}?\s*", " log10 ", t)
    t = re.sub(r"\\(sin|cos|tan|ln|pi)", r" \1 ", t)
    t = t.replace("^\\circ", "°")
    t = re.sub(r"\|([^|]+)\|", r" abs(\1)", t).replace("[", "(").replace("]", ")")
    if re.search(r"[\\{},_&|=<>%]", t) or set(re.findall(r"[a-zA-Z]+\d*", t)) - set(NAMES) or not re.search(r"\d", t):
        return None
    t = re.sub(r"([\d.]+)°", r"(\1*DEG)", t).replace("^", "**")
    t = re.sub(r"(?<=[\d)])\s*(?=\()", "*", re.sub(r"\)\s*(?=[\da-z])", ")*", t))
    t = re.sub(r"(?<=\d)\s*(?=[a-z])|(?<=\bpi)\s*(?=[(\da-z])", "*", t)
    for f in NAMES:
        t = t.replace(f + "*(", f + "(") if f not in ("pi", "e") else t
    return t.replace("log**10", "log10").replace("log1*0", "log10")

def value(code, shift=None):
    """The value, or the value with the decimal number number `shift` moved by half a unit in its last place."""
    if shift is not None:
        k, sign = shift
        m = list(re.finditer(r"(?<![\w.])\d+\.\d+", code))[k]
        half = 0.5 * 10 ** -len(m[0].split(".")[1])
        code = f"{code[:m.start()]}({float(m[0]) + sign * half!r}){code[m.end():]}"
    return float(eval(code, {"__builtins__": {}}, NAMES | {"DEG": DEG}))

def room(code):
    """How far rounding in the printed numbers can move the result."""
    v = value(code); n = len(re.findall(r"(?<![\w.])\d+\.\d+", code))
    return sum(max(abs(value(code, (k, s)) - v) for s in (1, -1)) for k in range(n))

def chains(text):
    for math_, million in re.findall(r"\$([^$]*)\$( million)?", text):
        body = re.sub(r"\\text\{[^{}]*\}", " ", math_)
        if "matrix" in body or "\\int" in body:
            continue
        parts = re.split(r"(\\approx|=)", body)
        if million:
            parts[-1] += "\\cdot10^6"
        yield list(zip(["="] + parts[1::2], parts[::2]))

def last_place(side):
    """Half a unit in the last place of a rounded whole number: 0.5 for 217, 5 for 430."""
    m = re.fullmatch(r"\s*-?(\d+?)(0*)\s*", side.replace("{,}", "").replace("^\\circ", ""))
    return 0.5 * 10 ** len(m[2]) if m and int(m[1]) else 0

def main():
    data = json.loads((ROOT / "workbook.json").read_text())
    good, bad, skipped = 0, [], []
    for w in data["weeks"]:
        for p in w["problems"]:
            texts = [(s["id"], x) for s in p["steps"] for x in (s["scene"], s["algebra"], *s["worked"])] + [(q["id"] + " hint", h) for q in p["questions"] for h in q["hints"]] + [(p["id"] + " closing", p["closing"])]
            texts += [(p["id"] + " data", x) for x in p["modelSpec"]["data"] + p["modelSpec"]["assume"]] + [(p["id"] + " sentence", p["context"])]
            for where, text in texts:
                for sides in chains(text):
                    last = None
                    for sign, side in sides:
                        code = python(side)
                        try:
                            v, r = value(code), room(code)
                        except Exception:
                            if re.search(r"\d\s*[(/+*-]|\\frac", side):
                                skipped.append((where, side.strip()))
                            last = None if code is None else last
                            continue
                        contradiction = last is not None and last[0] == 0 and sign == "="  # as in 0 = -20, a system without a solution
                        mod2 = last is not None and re.fullmatch(r"[01+ ]+", last[2]) and side.strip() in "01"  # sums in Hamming's code
                        if last is not None and not contradiction and not mod2:
                            good += 1
                            allowed = 1.02 * (r + last[1] + (last_place(side) if sign == "\\approx" else 0)) + 1e-9 * abs(v)
                            same_unit = v / DEG if side.strip().endswith("^\\circ") and "°" not in last[2] and "circ" not in last[2] and "arc" not in last[2] else v
                            if min(abs(v - last[0]), abs(same_unit - last[0]) if same_unit != v and abs(same_unit - last[0]) < 0.1 else 9e99) > allowed:
                                bad.append(f"{where}: {last[2].strip()} = {last[0]:.6g}, but the text says {side.strip()}")
                        last = (v, r, side)
    for b in bad:
        print("  !", b)
    if "--skipped" in sys.argv:
        for s in skipped:
            print("  ?", *s)
    if bad:
        sys.exit(f"FAIL: {len(bad)} of {good} equalities do not hold.")
    print(f"PASS: {good} printed equalities between numbers hold to the digits shown ({len(skipped)} not read).")

if __name__ == "__main__":
    main()
