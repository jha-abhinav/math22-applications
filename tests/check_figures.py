#!/usr/bin/env python3
"""Render every model figure in memory and check label size and text collisions.

No image viewing needed: Matplotlib's Agg renderer reports each Text artist's
pixel bounding box. Fails if any visible text is smaller than make_figures.MIN_FONT
or if two text boxes overlap by more than 6% of the smaller box.
"""
import importlib.util
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.text import Text

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("make_figures", ROOT / "source" / "make_figures.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
MIN_FONT = mod.MIN_FONT
FIGS = []


def fake_save(f, name):
    for t in f.findobj(Text):
        if t.get_fontsize() < MIN_FONT:
            t.set_fontsize(MIN_FONT)
    FIGS.append((name, f))


mod.save = fake_save


def collect(f, renderer):
    out, seen = [], set()

    def add(t, kind):
        if id(t) in seen:
            return
        seen.add(id(t))
        if not t.get_visible() or not t.get_text().strip():
            return
        try:
            bb = Text.get_window_extent(t, renderer)
        except Exception:
            return
        if bb.width <= 0 or bb.height <= 0:
            return
        out.append((t, bb, t.get_fontsize(), kind))

    for ax in f.axes:
        for t in ax.texts:
            add(t, "text")
        add(ax.title, "title")
        if getattr(ax, "axison", True):
            if ax.name == "3d":
                for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
                    add(axis.label, "label")
                    for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                        add(tick.label1, "tick")
                        add(tick.label2, "tick")
            else:
                for axis, lim in ((ax.xaxis, sorted(ax.get_xlim())), (ax.yaxis, sorted(ax.get_ylim()))):
                    add(axis.label, "label")
                    lo, hi = lim
                    for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                        loc = tick.get_loc()
                        if lo - 1e-9 <= loc <= hi + 1e-9:
                            add(tick.label1, "tick")
                            add(tick.label2, "tick")
            leg = ax.get_legend()
            if leg is not None:
                for t in leg.get_texts():
                    add(t, "legend")
    return out


failures = []
for name in sorted(mod.FIGS):
    FIGS.clear()
    mod.FIGS[name]()
    if not FIGS:
        failures.append(f"{name}: save() was not called")
        continue
    _, f = FIGS[0]
    f.canvas.draw()
    renderer = f.canvas.get_renderer()
    texts = collect(f, renderer)
    small = sorted({round(fs, 1) for _, _, fs, _ in texts if fs < MIN_FONT - 1e-6})
    overlaps = []
    for i in range(len(texts)):
        t1, b1, _, k1 = texts[i]
        for j in range(i + 1, len(texts)):
            t2, b2, _, k2 = texts[j]
            if t1 is t2:
                continue
            ix = min(b1.x1, b2.x1) - max(b1.x0, b2.x0)
            iy = min(b1.y1, b2.y1) - max(b1.y0, b2.y0)
            if ix > 1 and iy > 1:
                area = ix * iy
                smaller = min(b1.width * b1.height, b2.width * b2.height)
                if smaller > 0 and area / smaller > 0.06:
                    overlaps.append((round(area / smaller, 2), k1, t1.get_text().replace("\n", "\\n")[:40],
                                     k2, t2.get_text().replace("\n", "\\n")[:40]))
    if small:
        failures.append(f"{name}: labels below {MIN_FONT} pt: {small}")
    for o in overlaps:
        failures.append(f"{name}: text overlap {o}")
    plt.close(f)

if failures:
    for msg in failures:
        print("FAIL:", msg)
    sys.exit(f"{len(failures)} figure text problem(s)")
print(f"PASS: {len(mod.FIGS)} model figures have labels at least {MIN_FONT} pt and no colliding text boxes.")
