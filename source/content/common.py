"""Small helpers so each week module reads like the worksheet it produces."""

OPENSTAX = "https://openstax.org/books/calculus-volume-3/pages/"


def Q(prompt, expected, units, hints, kind="number", **extra):
    q = {"prompt": prompt, "expected": expected, "units": units, "kind": kind, "tolerance": 1e-05, "hints": list(hints)}
    q.update(extra)
    return q


def P(**kw):
    kw.setdefault("extension", False)
    return kw
