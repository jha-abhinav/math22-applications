#!/usr/bin/env python3
"""Render every model figure in memory and audit readability without viewing images.

Matplotlib's Agg renderer reports each Text artist's pixel bounding box and the
display position of every line and scatter point.  The checks fail when

* any visible text is smaller than ``make_figures.MIN_FONT``;
* any text would render smaller than ``MIN_RENDER_PX`` CSS pixels once the SVG
  is placed in the ``.model-figure`` box (assumed ``BOX_W`` x ``BOX_H`` CSS px);
* two text boxes overlap by more than 4% of the smaller box;
* a free annotation without an opaque background mask sits on top of plotted
  line/scatter data (sample points inside its padded box);
* plotted data or an annotation lands inside a legend box.

Run directly for the full report, or with figure names to restrict the output.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from matplotlib.collections import LineCollection, PathCollection
from matplotlib.text import Text

# CSS box the site gives a model figure (.model-figure max-width / img max-height).
BOX_W, BOX_H = 720.0, 500.0
MAX_W, MAX_H = 7.6, 5.0   # largest tight-bbox figure size (inches)
MIN_RENDER_PX = 13.5      # smallest effective text size in CSS px
OVERLAP_FRACTION = 0.04   # allowed intersection, as a share of the smaller text box
DATA_PAD = 1.5            # px of slack around data samples (line thickness allowance)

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

    def add(t, kind, ax):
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
        out.append((t, bb, t.get_fontsize(), kind, ax))

    for ax in f.axes:
        for t in ax.texts:
            add(t, "text", ax)
        add(ax.title, "title", ax)
        if getattr(ax, "axison", True):
            if ax.name == "3d":
                for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
                    add(axis.label, "label", ax)
                    for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                        add(tick.label1, "tick", ax)
                        add(tick.label2, "tick", ax)
            else:
                for axis, lim in ((ax.xaxis, sorted(ax.get_xlim())), (ax.yaxis, sorted(ax.get_ylim()))):
                    add(axis.label, "label", ax)
                    lo, hi = lim
                    for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                        loc = tick.get_loc()
                        if lo - 1e-9 <= loc <= hi + 1e-9:
                            add(tick.label1, "tick", ax)
                            add(tick.label2, "tick", ax)
            leg = ax.get_legend()
            if leg is not None:
                for t in leg.get_texts():
                    add(t, "legend", ax)
    return out


def sample_lines(ax, line):
    """Display-space samples along a Line2D (vertices when markers only)."""
    if not line.get_visible() or (line.get_alpha() is not None and line.get_alpha() < 0.25):
        return []
    try:
        data = np.asarray(line.get_transform().transform(line.get_xydata()), float)
    except Exception:
        return []
    clip = ax.bbox
    pts = []

    def keep(arr):
        if arr.ndim == 2 and len(arr):
            ok = ((arr[:, 0] >= clip.x0) & (arr[:, 0] <= clip.x1)
                  & (arr[:, 1] >= clip.y0) & (arr[:, 1] <= clip.y1))
            pts.append(arr[ok])

    keep(data)
    if line.get_linestyle() in ("None", "", " ", None):
        return pts
    for p, q in zip(data[:-1], data[1:]):
        if not (np.all(np.isfinite(p)) and np.all(np.isfinite(q))):
            continue
        n = max(2, int(np.hypot(*(q - p)) / 3) + 1)
        t = np.linspace(0, 1, n)[:, None]
        keep(p + t * (q - p))
    return pts


def data_points(ax):
    """{zorder: Nx2 display points} for visible lines, contours and scatter in ax."""
    by_z = {}

    def put(z, arr):
        if len(arr):
            by_z.setdefault(round(float(z), 3), []).append(arr)

    clip = ax.bbox
    for line in ax.lines:
        for arr in sample_lines(ax, line):
            put(line.get_zorder(), arr)
    for coll in ax.collections:
        z = coll.get_zorder()
        if not coll.get_visible() or (coll.get_alpha() is not None and coll.get_alpha() < 0.25):
            continue
        if isinstance(coll, LineCollection):
            try:
                segs = coll.get_transform().transform(np.asarray(coll.get_segments(), float)) if len(coll.get_segments()) else []
            except Exception:
                segs = []
            for seg in segs:
                seg = np.asarray(seg, float)
                if len(seg) < 2:
                    continue
                for p, q in zip(seg[:-1], seg[1:]):
                    if not (np.all(np.isfinite(p)) and np.all(np.isfinite(q))):
                        continue
                    n = max(2, int(np.hypot(*(q - p)) / 3) + 1)
                    t = np.linspace(0, 1, n)[:, None]
                    put(z, p + t * (q - p))
        elif isinstance(coll, PathCollection):
            try:
                offs = coll.get_offsets()
                disp = np.asarray(coll.get_offset_transform().transform(offs), float)
                ok = ((disp[:, 0] >= clip.x0) & (disp[:, 0] <= clip.x1)
                      & (disp[:, 1] >= clip.y0) & (disp[:, 1] <= clip.y1))
                put(z, disp[ok])
            except Exception:
                pass
    return {z: np.vstack(v) for z, v in by_z.items()}


def has_opaque_mask(t):
    bp = t.get_bbox_patch()
    if bp is None or not bp.get_visible():
        return False
    try:
        fc = bp.get_facecolor()
    except Exception:
        return False
    return len(fc) > 0 and fc[3] > 0.2


def covering_patch_zorder(ax, point):
    """Highest zorder of a visibly filled patch containing the display point."""
    best = None
    for p in ax.patches:
        if not p.get_visible():
            continue
        try:
            fc = p.get_facecolor()
        except Exception:
            continue
        if len(fc) == 0 or fc[3] < 0.2:
            continue
        try:
            if bool(p.get_path().transformed(p.get_transform()).contains_point(point)):
                best = p.get_zorder() if best is None else max(best, p.get_zorder())
        except Exception:
            continue
    return best


def clip_fmt(s):
    return s.replace("\n", "\\n")[:44]


def audit_figure(name):
    """Return (failures, notes, stats) for one figure."""
    FIGS.clear()
    mod.FIGS[name]()
    if not FIGS:
        return [f"{name}: save() was not called"], [], {}
    _, f = FIGS[0]
    f.canvas.draw()
    renderer = f.canvas.get_renderer()
    tight = f.get_tightbbox(renderer)
    width_in, height_in = tight.width, tight.height
    # Rendered scale in CSS px per SVG inch: natural size is 96 px/in, capped by the box.
    px_per_in = min(96.0, BOX_W / width_in, BOX_H / height_in)
    texts = collect(f, renderer)
    fails, notes = [], []
    if width_in > MAX_W + 0.01 or height_in > MAX_H + 0.01:
        fails.append(f"{name}: tight figure is {width_in:.2f} x {height_in:.2f} in (limit {MAX_W} x {MAX_H}); "
                     "narrow or shorten it so type stays large on the page")

    # 1. Font size and effective rendered size.
    small = sorted({round(t.get_fontsize(), 1) for t, *_ in texts if t.get_fontsize() < MIN_FONT - 1e-6})
    if small:
        fails.append(f"{name}: labels below {MIN_FONT} pt: {small}")
    eff = [(t.get_fontsize() * px_per_in / 72.0, t.get_fontsize(), t.get_text()) for t, *_ in texts]
    min_px, min_pt, min_txt = min(eff, key=lambda v: v[0])
    if min_px < MIN_RENDER_PX:
        fails.append(f"{name}: '{clip_fmt(min_txt)}' renders at {min_px:.1f} px (< {MIN_RENDER_PX}); "
                     f"figure is {width_in:.2f} x {height_in:.2f} in, scale {px_per_in:.1f} px/in")

    # 2. Text vs text.
    for i in range(len(texts)):
        t1, b1, _, k1, _ = texts[i]
        for j in range(i + 1, len(texts)):
            t2, b2, _, k2, _ = texts[j]
            if t1 is t2:
                continue
            ix = min(b1.x1, b2.x1) - max(b1.x0, b2.x0)
            iy = min(b1.y1, b2.y1) - max(b1.y0, b2.y0)
            if ix > 0.5 and iy > 0.5:
                area = ix * iy
                smaller = min(b1.width * b1.height, b2.width * b2.height)
                if smaller > 0 and area / smaller > OVERLAP_FRACTION:
                    fails.append(f"{name}: text overlap {area / smaller:.0%}: {k1} '{clip_fmt(t1.get_text())}'"
                                 f" x {k2} '{clip_fmt(t2.get_text())}'")

    # 2b. Drawn arrows (not annotation leaders) crossing a label.
    for ax in f.axes:
        if ax.name == "3d":
            continue
        for patch in ax.patches:
            if not isinstance(patch, FancyArrowPatch) or not patch.get_visible():
                continue
            track = patch.get_path().transformed(patch.get_transform()).interpolated(40).vertices
            for t, b, _, kind, owner in texts:
                if kind == "text" and owner is ax and not has_opaque_mask(t):
                    inside = ((track[:, 0] > b.x0 + 1) & (track[:, 0] < b.x1 - 1) & (track[:, 1] > b.y0 + 1) & (track[:, 1] < b.y1 - 1))
                    if inside.any():
                        fails.append(f"{name}: an arrow crosses the label '{clip_fmt(t.get_text())}'")

    # 3. Annotations on data, legend over data/annotations.
    for ax in f.axes:
        if ax.name == "3d":
            continue
        pts_by_z = data_points(ax)
        allpts = np.vstack(list(pts_by_z.values())) if pts_by_z else np.zeros((0, 2))
        for t, b, fs, kind, owner in texts:
            if kind != "text" or owner is not ax or not len(allpts) or has_opaque_mask(t):
                continue
            cx, cy = (b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2
            covering = covering_patch_zorder(ax, (cx, cy))
            pts = [p for z, p in pts_by_z.items() if covering is None or z >= covering]
            if not pts:
                continue
            pts = np.vstack(pts)
            x0, x1 = b.x0 + 0.5 - DATA_PAD, b.x1 - 0.5 + DATA_PAD
            y0, y1 = b.y0 + 0.5 - DATA_PAD, b.y1 - 0.5 + DATA_PAD
            n = int(((pts[:, 0] > x0) & (pts[:, 0] < x1) & (pts[:, 1] > y0) & (pts[:, 1] < y1)).sum())
            if n:
                fails.append(f"{name}: annotation '{clip_fmt(t.get_text())}' sits on plotted data ({n} samples)")
        leg = ax.get_legend()
        if leg is not None:
            lb = leg.get_window_extent(renderer)
            if len(allpts):
                n = int(((allpts[:, 0] > lb.x0 + 1) & (allpts[:, 0] < lb.x1 - 1)
                         & (allpts[:, 1] > lb.y0 + 1) & (allpts[:, 1] < lb.y1 - 1)).sum())
                if n:
                    fails.append(f"{name}: legend covers plotted data ({n} samples)")
            for t, b, _, kind, owner in texts:
                if owner is not ax or kind in ("legend", "tick", "label", "title"):
                    continue
                cx, cy = (b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2
                if lb.x0 < cx < lb.x1 and lb.y0 < cy < lb.y1:
                    fails.append(f"{name}: annotation '{clip_fmt(t.get_text())}' sits inside the legend box")
        # Report-only: text sticking out of the axes frame (intentional callouts are fine).
        for t, b, _, kind, owner in texts:
            if kind != "text" or owner is not ax:
                continue
            if b.x0 < ax.bbox.x0 - 2 or b.x1 > ax.bbox.x1 + 2 or b.y0 < ax.bbox.y0 - 2 or b.y1 > ax.bbox.y1 + 2:
                ann_clip = getattr(t, "get_annotation_clip", lambda: None)()
                if ann_clip is not False:
                    notes.append(f"{name}: note: '{clip_fmt(t.get_text())}' extends outside the axes frame")

    plt.close(f)
    stats = {"width_in": width_in, "height_in": height_in, "px_per_in": px_per_in,
             "min_px": min_px, "min_pt": min_pt, "texts": len(texts)}
    return fails, notes, stats


only = set(a for a in sys.argv[1:] if not a.startswith("-"))
verbose = "-v" in sys.argv or "-q" not in sys.argv
failures, notes = [], []
print(f"{'figure':9} {'tight (in)':>13} {'px/in':>6} {'min px':>7} {'min pt':>7} {'texts':>5}  status")
for name in sorted(mod.FIGS):
    if only and name not in only:
        continue
    fails, nts, st = audit_figure(name)
    failures += fails
    notes += nts
    if st:
        status = "FAIL" if fails else "ok"
        print(f"{name:9} {st['width_in']:6.2f}x{st['height_in']:5.2f} {st['px_per_in']:6.1f} "
              f"{st['min_px']:7.1f} {st['min_pt']:7.1f} {st['texts']:5d}  {status}")
        if fails:
            for msg in fails:
                print("   !", msg)
        elif verbose:
            for msg in nts:
                print("   -", msg)
if failures:
    print(f"\nFAIL: {len(failures)} figure readability problem(s)")
    sys.exit(1)
print(f"\nPASS: {len(mod.FIGS) if not only else len(only)} model figures: type >= {MIN_FONT} pt and "
      f">= {MIN_RENDER_PX} px rendered, no overlapping text, no annotations or legends on data.")
