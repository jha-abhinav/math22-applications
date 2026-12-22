"""Small helpers so each week module reads like the worksheet it produces."""

OPENSTAX = "https://openstax.org/books/calculus-volume-3/pages/"


def Q(prompt, expected, units, hints, kind="number", **extra):
    q = {"prompt": prompt, "expected": expected, "units": units, "kind": kind, "tolerance": 1e-05, "hints": list(hints)}
    q.update(extra)
    return q


def matrix(prompt, expected, hints, cols=None, rows=None, bar=None, compare="entries", note="", **extra):
    """A matrix entered box by box. compare="rows" accepts any nonzero multiple of a row (the same equation);
    bar=k draws the augmentation bar after column k. note is one short line below the boxes, only if needed."""
    return Q(prompt, expected, "", hints, "matrix", cols=cols, rows=rows, bar=bar, compare=compare, note=note, **extra)


def field(name, expected, units="", lead=None, **extra):
    """One named box. name is used in feedback, lead is the text before the box (math allowed).
    A formula is compared at sample points: at=points(c=[0, 50, 100])."""
    return {"name": name, "lead": lead or name, "expected": expected, "units": units} | extra


def points(**values):
    """Sample points for a formula box: points(x=[1, 2], y=[3, 5]) gives (1, 3) and (2, 5)."""
    return [dict(zip(values, v)) for v in zip(*values.values(), strict=True)]


def fields(prompt, boxes, hints, **extra):
    """Several named boxes checked together."""
    return Q(prompt, None, "", hints, "fields", fields=list(boxes), **extra)


def choice(prompt, options, expected, hints):
    return Q(prompt, str(expected), "", hints, "choice", options=list(options))


def step(title, scene, algebra, *questions, worked, picture=False, space=3.0):
    """One step of a problem. Say each thing once:
    scene gives the idea in the language of the field, and algebra says what it looks like in the calculus (leave
    it "" where the calculus plays no part). The page labels the two with the problem's views. The question gives the task and says where its data is, either
    [[data]] (a link to the published values at the top of the problem) or "Step n"; worked gives the decisive steps.
    Values from the top of the problem are not repeated in a step. picture=True offers the model figure for comparison here;
    space is the working room in cm left on the printed worksheet."""
    return {"title": title, "scene": scene, "algebra": algebra, "questions": list(questions),
            "worked": [worked] if isinstance(worked, str) else list(worked), "picture": picture, "space": space}


def numbered(problem, pid):
    """Copy of a problem with question ids. A problem in steps gets ids such as w02-p1-s3 (w02-p1-s3a, -s3b when the
    step has several checks) and a flat "questions" list; its steps then refer to the questions by id."""
    p = dict(problem, id=pid)
    if "steps" not in p:
        p["questions"] = [dict(q, id=f"{pid}-{label}", label=label) for label, q in zip("abc", p["questions"])]
        return p
    steps, flat = [], []
    for i, s in enumerate(p["steps"], 1):
        several = len(s["questions"]) > 1
        qs = [dict(q, id=f"{pid}-s{i}{label if several else ''}", label=label if several else "") for label, q in zip("abcdef", s["questions"])]
        steps.append({k: v for k, v in s.items() if k != "questions"} | {"id": f"{pid}-s{i}", "checks": [q["id"] for q in qs]})
        flat += qs
    p["steps"], p["questions"] = steps, flat
    return p


def P(**kw):
    kw.setdefault("extension", False)
    return kw
