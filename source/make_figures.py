#!/usr/bin/env python3
"""Draw one model figure per problem from the model equations (Matplotlib, SVG)."""
import os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Circle, Polygon, FancyArrowPatch, Rectangle, Wedge, Arc
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

OUT = Path(__file__).resolve().parents[1] / "dist" / "assets" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
PNG = Path(__file__).resolve().parent / "figures_png"  # raster copies for the PDFs (not served)
PNG.mkdir(exist_ok=True)
INK, TEAL, ACC, MUTED, LIGHT, GOLD = "#173d38", "#1d7165", "#b34a2c", "#566860", "#e4eee6", "#876110"
MIN_FONT = 11.0  # smallest type allowed in any figure; anything smaller is raised in save()
plt.rcParams.update({
    "font.size": 12.0, "axes.labelsize": 12.5, "axes.titlesize": 13.0,
    "xtick.labelsize": 11.5, "ytick.labelsize": 11.5, "legend.fontsize": 11.5,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK, "axes.titlecolor": INK, "text.color": INK,
    "axes.linewidth": 0.9, "xtick.color": MUTED, "ytick.color": MUTED,
    "xtick.major.width": 0.8, "ytick.major.width": 0.8, "xtick.major.size": 3.5, "ytick.major.size": 3.5,
    "axes.spines.top": False, "axes.spines.right": False,
    "lines.solid_capstyle": "round", "patch.linewidth": 0.9,
    "figure.facecolor": "white", "savefig.facecolor": "white",
    "svg.fonttype": "path", "svg.hashsalt": "math-applications-figures-v1",
    "font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans",
    "figure.dpi": 100})
FIGS = {}

def fig(name):
    def deco(fn):
        FIGS[name] = fn
        return fn
    return deco

def arrow(ax, p, q, color=INK, lw=2, **kw):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=14, color=color, lw=lw, **kw))

def save(f, name):
    from matplotlib.text import Text
    for t in f.findobj(Text):
        if t.get_fontsize() < MIN_FONT:
            t.set_fontsize(MIN_FONT)
    f.savefig(OUT / f"{name}.svg", bbox_inches="tight", pad_inches=0.1, metadata={"Date": None})
    f.savefig(PNG / f"{name}.png", bbox_inches="tight", pad_inches=0.1, dpi=220)
    plt.close(f)

# ------------------------------------------------------------------ Week 2
@fig("w02-p1")
def _():
    f, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 4.0), gridspec_kw={"width_ratios": [1.65, 1]},
                               constrained_layout=True)
    run = np.sqrt(1740**2 - 744**2)
    xs = np.linspace(0, run, 200); prof = 744 * (xs / run - 0.12 * np.sin(2 * np.pi * xs / run))
    a1.plot(xs, prof, color=MUTED, lw=1.5, ls="--", label="track (schematic)")
    arrow(a1, (0, 0), (run, 744), TEAL)
    a1.text(740, 735, r"$\mathbf{d}=\langle1572.9,\ 744\rangle$ m", color=TEAL,
            ha="center", va="center", fontsize=12.5)
    a1.add_patch(Arc((0, 0), 500, 500, theta1=0, theta2=25.3, color=ACC, lw=1.5))
    a1.annotate(r"$\theta\approx25^\circ$", xy=(225, 55), xytext=(520, 42), color=ACC, fontsize=12,
                va="center", arrowprops=dict(arrowstyle="-", color=ACC, lw=0.8))
    a1.plot([0, run], [0, 0], color=MUTED, lw=0.8)
    a1.annotate("valley station", xy=(0, 0), xytext=(50, -95), color=INK, fontsize=11.5,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    a1.annotate("mountain station", xy=(run, 744), xytext=(1565, 810), ha="right", color=INK,
                fontsize=11.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    a1.set_xlabel("horizontal distance x (m)"); a1.set_ylabel("height z (m)")
    a1.set_xlim(-60, 1700); a1.set_ylim(-160, 880)
    a1.legend(loc="lower right", frameon=False, fontsize=11.5)
    a1.set_title("The whole ride", color=INK, fontsize=13)
    ang = np.arctan(1.1)
    a2.plot([-1.2, 1.2], [-1.32, 1.32], color=MUTED, lw=3, solid_capstyle="round")
    off = np.array([-np.sin(ang), np.cos(ang)]) * 0.12
    arrow(a2, tuple(off), tuple(off + np.array([np.cos(ang), np.sin(ang)])), TEAL)
    a2.text(0.14, 0.98, r"$\mathbf{u}$", color=TEAL, fontsize=13, ha="center", va="center")
    arrow(a2, (0, 0), (0, -1.5), INK)
    a2.text(0.66, -1.22, r"$\mathbf{W}$", color=INK, fontsize=13, ha="center", va="center")
    wv = np.array([0, -1.5]); uu = np.array([np.cos(ang), np.sin(ang)])
    al = (wv @ uu) * uu; pe = wv - al
    arrow(a2, (0, 0), tuple(al), ACC, lw=1.8)
    a2.text(-1.35, -0.45, "along\nthe track", color=ACC, fontsize=11.5, ha="center", va="center")
    arrow(a2, (0, 0), tuple(pe), GOLD, lw=1.5)
    a2.text(1.52, -0.55, "across\nthe track", color=GOLD, fontsize=11.5, ha="center", va="center")
    a2.plot([al[0], wv[0]], [al[1], wv[1]], color=MUTED, lw=0.8, ls=":")
    a2.plot([pe[0], wv[0]], [pe[1], wv[1]], color=MUTED, lw=0.8, ls=":")
    a2.add_patch(Arc((0, 0), 0.6, 0.6, theta1=0, theta2=np.degrees(ang), color=ACC))
    a2.text(0.86, 0.18, r"$47.7^\circ$", color=ACC, fontsize=11.5, ha="center", va="center")
    a2.plot([0, 0.45], [0, 0], color=MUTED, lw=0.8)
    a2.set_aspect("equal"); a2.axis("off")
    a2.set_xlim(-1.95, 2.25); a2.set_ylim(-1.75, 1.55)
    a2.set_title("Steepest section (110%)", color=INK, fontsize=13)
    save(f, "w02-p1")

@fig("w02-p2")
def _():
    f = plt.figure(figsize=(7.2, 4.6), constrained_layout=True); ax = f.add_subplot(111, projection="3d")
    P, Q, R = np.array([0, 0, 2]), np.array([1.6, 0, 2]), np.array([0, -0.9, 1.6]); S4 = Q + (R - P)
    ax.add_collection3d(__import__("mpl_toolkits.mplot3d.art3d", fromlist=["Poly3DCollection"]).Poly3DCollection(
        [[P, Q, S4, R]], facecolor="#9fc4b8", edgecolor=INK, alpha=0.8))
    for p, lab, o in ((P, "P", (0.04, 0.04, 0.06)), (Q, "Q", (0.04, 0.04, 0.06)), (R, "R", (-0.12, -0.1, -0.08))):
        ax.text(*(p + np.array(o)), lab, color=INK, fontsize=12.5)
    N = np.cross(R - P, Q - P); N = N / np.linalg.norm(N) * 0.9
    c = (P + S4) / 2
    ax.quiver(*c, *N, color=TEAL, lw=2.5, arrow_length_ratio=0.15); ax.text(*(c + N * 1.08), r"$\mathbf{N}$", color=TEAL, fontsize=13)
    al = np.radians(90 - 36.9583 + 23.44); sv = np.array([0, -np.cos(al), np.sin(al)]) * 0.95
    ax.quiver(*c, *sv, color=ACC, lw=2.5, arrow_length_ratio=0.15); ax.text(*(c + sv * 1.1 + np.array([0, -0.1, 0])), "toward\nthe sun", color=ACC, fontsize=11.5)
    ax.quiver(*P, *(Q - P), color=INK, lw=1.2, arrow_length_ratio=0.08); ax.quiver(*P, *(R - P), color=INK, lw=1.2, arrow_length_ratio=0.12)
    ax.set_xlabel("east (m)"); ax.set_ylabel("north (m)"); ax.set_zlabel("up (m)")
    ax.set_xticks([0, 0.8, 1.6]); ax.set_yticks([-0.9, 0]); ax.set_zticks([1.6, 2, 2.4, 2.8])
    ax.set_xlim(-0.2, 1.8); ax.set_ylim(-1.4, 0.4); ax.set_zlim(1.4, 3.1); ax.view_init(elev=18, azim=-58)
    ax.set_box_aspect((2, 1.8, 1.7))
    save(f, "w02-p2")

@fig("w02-p3")
def _():
    f, ax = plt.subplots(figsize=(7.0, 4.7), constrained_layout=True)
    ax.add_patch(Circle((0, 0), 1, facecolor="#dbe8e0", edgecolor=INK, lw=1.4))
    ax.plot([-1.55, 1.55], [0, 0], color=MUTED, lw=1)
    ax.text(1.10, 0.05, "equatorial plane", color=MUTED, fontsize=11.5, va="bottom", ha="left")
    i = np.radians(51.6); ax.plot([-1.5 * np.cos(i), 1.5 * np.cos(i)], [-1.5 * np.sin(i), 1.5 * np.sin(i)], color=TEAL, lw=2.4)
    ax.text(1.02, 1.20, "orbital plane", color=TEAL, fontsize=11.5, va="center", ha="left")
    n = np.array([-np.sin(i), np.cos(i)]); arrow(ax, (0, 0), tuple(0.75 * n), ACC)
    ax.text(*(0.82 * n + np.array([-0.06, 0.0])), r"$\mathbf{n}$", color=ACC, fontsize=13, ha="center", va="center")
    ax.add_patch(Arc((0, 0), 0.6, 0.6, theta1=0, theta2=51.6, color=TEAL))
    ax.text(0.62, 0.16, r"$i=51.6^\circ$", color=TEAL, fontsize=11.5, ha="center", va="center")
    ph = np.radians(45.6); pl = np.array([np.cos(ph), np.sin(ph)])
    ax.plot(*pl, "o", color=INK)
    ax.annotate("place at latitude $\\varphi$", xy=(pl[0] + 0.01, pl[1] - 0.02), xytext=(1.04, 0.80),
                color=INK, fontsize=11.5, va="center", ha="left",
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    proj = pl - (pl @ np.array([np.cos(i), np.sin(i)])) * np.array([np.cos(i), np.sin(i)])
    foot = pl - proj
    ax.plot([pl[0], foot[0]], [pl[1], foot[1]], color=INK, ls="--", lw=1.4)
    ax.annotate(r"distance $|\mathbf{p}\cdot\mathbf{n}|$", ((pl[0] + foot[0]) / 2, (pl[1] + foot[1]) / 2),
                (1.08, 0.46), color=INK, fontsize=11.5, va="center",
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax.text(0.02, 1.05, "N", color=MUTED, fontsize=11.5)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-1.75, 2.55); ax.set_ylim(-1.35, 1.55)
    save(f, "w02-p3")

# ------------------------------------------------------------------ Week 3
@fig("w03-p1")
def _():
    f, ax = plt.subplots(figsize=(7.2, 4.2), constrained_layout=True)
    h = np.linspace(1.4, 2.0, 200)
    for c, col in ((18.5, TEAL), (25, ACC), (30, INK)):
        ax.plot(h, c * h**2, color=col, lw=2); ax.text(2.02, c * 4, f"B = {c}", color=col, va="center", fontsize=11.5)
    ax.fill_between(h, 18.5 * h**2, 25 * h**2, color=LIGHT)
    ax.annotate("healthy-weight band", xy=(1.77, 65), xytext=(1.45, 110), color=TEAL, fontsize=11.5,
                va="center", ha="left", arrowprops=dict(arrowstyle="-", color=TEAL, lw=0.9))
    ax.plot(1.75, 70, "o", color=INK)
    ax.annotate("(1.75 m, 70 kg)", xy=(1.752, 68.0), xytext=(1.77, 39), color=INK, fontsize=11.5,
                va="center", ha="left", arrowprops=dict(arrowstyle="-", color=INK, lw=0.8))
    for hh, ytxt in ((1.6, 41.5), (1.9, 56.5)):
        ax.annotate("", (hh, 25 * hh**2), (hh, 18.5 * hh**2), arrowprops=dict(arrowstyle="<->", color=GOLD, lw=1.6))
        ax.text(hh + 0.01, ytxt, f"{6.5*hh**2:.1f} kg", color=GOLD, fontsize=11.5, va="center", ha="left")
    ax.set_xlabel("height h (m)"); ax.set_ylabel("weight w (kg)")
    ax.set_xlim(1.4, 2.17); ax.set_ylim(28, 125)
    save(f, "w03-p1")

@fig("w03-p2")
def _():
    f, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.9), gridspec_kw={"width_ratios": [1, 1.2]},
                               constrained_layout=True)
    x = np.linspace(-11.5, 11.5, 400); X, Y = np.meshgrid(x, x); Z = 3776 * np.exp(-np.hypot(X, Y) / 7)
    cs = a1.contour(X, Y, Z, levels=[1000, 2000, 2305, 3000],
                    colors=[TEAL, TEAL, ACC, TEAL], linestyles=["solid", "solid", "dashed", "solid"], linewidths=1.5)
    a1.clabel(cs, fmt={1000: "1000", 2000: "2000", 2305: "2305", 3000: "3000"}, fontsize=11.5,
              manual=[(0, 9.317), (4.456, 0), (-2.44, 2.44), (0, -1.611)])
    a1.plot(0, 0, "^", color=INK)
    a1.set_aspect("equal"); a1.set_xlabel("x (km east)"); a1.set_ylabel("y (km north)")
    a1.set_xlim(-11.5, 11.5); a1.set_ylim(-11.5, 11.5)
    a1.set_xticks([-10, -5, 0, 5, 10]); a1.set_yticks([-10, -5, 0, 5, 10])
    a1.set_title("Contour map", color=INK, fontsize=13)
    xx = np.linspace(-14, 14, 400); a2.plot(xx, 3776 * np.exp(-np.abs(xx) / 7), color=INK, lw=2)
    for c in (1000, 2000, 3000):
        a2.axhline(c, color=TEAL, lw=0.9, ls=":")
        a2.text(14.4, c + 110, f"{c}", color=TEAL, fontsize=11.5, va="bottom", ha="right")
    a2.set_xlabel("x (km), along y = 0"); a2.set_ylabel("elevation (m)")
    a2.set_title("Trace y = 0 (side view)", color=INK, fontsize=13)
    a2.set_xlim(-14.5, 14.8); a2.set_ylim(0, 4150)
    a2.set_xticks([-10, -5, 0, 5, 10])
    save(f, "w03-p2")

@fig("w03-p3")
def _():
    f, ax = plt.subplots(figsize=(7.2, 4.8), constrained_layout=True)
    for c, col in ((-0.5, MUTED), (0, INK), (0.6, TEAL), (0.8, ACC)):
        k = (1 + c) / (1 - c); R = np.linspace(0, min(0.55, 0.55 / k), 50); ax.plot(R, k * R, color=col, lw=2)
    ax.fill_between([0, 0.55], [0, 0], [0, 0.55], color="#e8eef3")
    ax.text(0.36, 0.03, "water, bare ground", color=MUTED, fontsize=11, va="center", ha="left")
    ax.plot(0.05, 0.45, "o", color=ACC)
    ax.annotate("reed bed", xy=(0.05, 0.45), xytext=(-0.025, 0.50), color=ACC, fontsize=11.5,
                va="center", ha="right", arrowprops=dict(arrowstyle="-", color=ACC, lw=0.8))
    ax.plot(0, 0, "o", mfc="white", mec=INK, ms=8, zorder=5)
    ax.text(-0.02, -0.055, "excluded", color=INK, fontsize=11.5, ha="right", va="center")
    ax.text(0.095, 0.565, "0.8", color=ACC, fontsize=11.5, ha="left", va="bottom")
    ax.text(0.165, 0.575, "0.6", color=TEAL, fontsize=11.5, ha="left", va="bottom")
    ax.text(0.565, 0.57, "0", color=INK, fontsize=11.5, ha="left", va="bottom")
    ax.text(0.565, 0.183, "−0.5", color=MUTED, fontsize=11.5, ha="left", va="center")
    ax.set_xlabel("red reflectance R"); ax.set_ylabel("near-infrared reflectance N")
    ax.set_xlim(-0.15, 0.72); ax.set_ylim(-0.08, 0.62)
    ax.set_aspect("equal")
    ax.set_xticks([0, 0.2, 0.4, 0.6]); ax.set_yticks([0, 0.2, 0.4, 0.6])
    ax.set_title("Constant-NDVI rays", color=INK, fontsize=13)
    save(f, "w03-p3")

# ------------------------------------------------------------------ Week 4
@fig("w04-p1")
def _():
    f, ax = plt.subplots(figsize=(7.2, 4.4), constrained_layout=True)
    V = np.linspace(5, 60, 300)
    W = lambda T, V: 13.12 + 0.6215 * T - 11.37 * V**0.16 + 0.3965 * T * V**0.16
    ax.plot(V, W(-20, V), color=INK, lw=2, label="formula, T = −20 °C")
    ax.plot([20, 30, 40], [-30, -33, -34], "o", color=ACC, label="chart (rounded)")
    s = 0.16 * 30**-0.84 * (-11.37 + 0.3965 * -20); vv = np.linspace(15, 45, 10)
    ax.plot(vv, W(-20, 30) + s * (vv - 30), color=TEAL, lw=1.6, label=f"tangent at 30 km/h, slope −{-s:.3f}")
    ax.plot([20, 40], [-30, -34], color=ACC, lw=1.4, ls="--", label="chart secant, slope −0.2")
    ax.set_xlabel("wind speed V (km/h)"); ax.set_ylabel("wind chill W (°C)")
    ax.set_xlim(5, 60); ax.set_ylim(-39, -21.5)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False, fontsize=11.5)
    save(f, "w04-p1")

@fig("w04-p2")
def _():
    c = lambda T, S, D: (1448.96 + 4.591 * T - 5.304e-2 * T**2 + 2.374e-4 * T**3 + 1.340 * (S - 35) + 1.630e-2 * D
                         + 1.675e-7 * D**2 - 1.025e-2 * T * (S - 35) - 7.139e-13 * T * D**3)
    f, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.9), constrained_layout=True)
    T = np.linspace(2, 30, 200); a1.plot(T, c(T, 35, 1000), color=INK, lw=2)
    a1.plot(T, c(10, 35, 1000) + 3.6007 * (T - 10), color=TEAL, lw=1.3, ls="--"); a1.plot(10, c(10, 35, 1000), "o", color=ACC)
    a1.set_xlabel("temperature T (°C)"); a1.set_ylabel("sound speed c (m/s)")
    a1.set_title("S = 35, D = 1000 m", color=INK, fontsize=12.5)
    a1.annotate(r"slope $c_T\approx3.60$", xy=(10, c(10, 35, 1000)), xytext=(14, 1459), color=TEAL, fontsize=11.5,
                va="center", ha="left", arrowprops=dict(arrowstyle="-", color=TEAL, lw=0.9))
    a1.set_xlim(2, 30); a1.set_ylim(1450, 1572)
    D = np.linspace(0, 4000, 200); a2.plot(D, c(10, 35, D), color=INK, lw=2)
    a2.plot(D, c(10, 35, 1000) + 0.016614 * (D - 1000), color=TEAL, lw=1.3, ls="--")
    a2.plot(1000, c(10, 35, 1000), "o", color=ACC)
    a2.set_xlabel("depth D (m)"); a2.set_title("T = 10 °C, S = 35", color=INK, fontsize=12.5)
    a2.set_ylabel("sound speed c (m/s)")
    a2.annotate(r"slope $c_D\approx0.0166$", xy=(1000, c(10, 35, 1000)), xytext=(1700, 1478), color=TEAL, fontsize=11.5,
                va="center", ha="left", arrowprops=dict(arrowstyle="-", color=TEAL, lw=0.9))
    a2.set_xlim(0, 4000); a2.set_ylim(1470, 1556)
    save(f, "w04-p2")

@fig("w04-p3")
def _():
    R, a, b = 8.314462618 / 101.325, 3.592, 0.04267
    P = lambda V, T: R * T / (V - b) - a / V**2
    f, ax = plt.subplots(figsize=(7.2, 4.6), constrained_layout=True)
    V = np.linspace(0.062, 0.5, 400)
    for T, col, dash, lab in ((280, MUTED, "-.", "280 K"), (303.96, ACC, "-", "304 K (critical)"), (343.15, TEAL, (0, (7, 1.5)), "343 K (70 °C)")):
        ax.plot(V, P(V, T), color=col, lw=2, ls=dash, label=lab)
    ax.plot(3 * b, P(3 * b, 303.96), "o", color=ACC)
    ax.annotate("critical point\n$P_V=P_{VV}=0$", (3 * b, P(3 * b, 303.96)), (0.17, 112), color=ACC, fontsize=11.5,
                arrowprops=dict(arrowstyle="-", color=ACC))
    s = -R * 343.15 / (0.2 - b)**2 + 2 * a / 0.2**3; vv = np.linspace(0.15, 0.25, 10)
    ax.plot(0.2, P(0.2, 343.15), "o", color=TEAL); ax.plot(vv, P(0.2, 343.15) + s * (vv - 0.2), color=INK, lw=1.2, ls="--")
    ax.set_ylim(0, 160); ax.set_xlabel("molar volume V (L/mol)"); ax.set_ylabel("pressure P (atm)")
    ax.legend(frameon=False, fontsize=11.5)
    save(f, "w04-p3")

# ------------------------------------------------------------------ Week 5
@fig("w05-p1")
def _():
    f, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 4.0), gridspec_kw={"width_ratios": [0.85, 1.15]},
                               constrained_layout=True)
    zz = np.linspace(0, 83.8, 100); rad = 5.55 * (0.75 * (1 - zz / 83.8)**2.2 + 0.25 * (1 - zz / 83.8))
    a1.fill_betweenx(zz, -rad, rad, color="#c9a27a", alpha=0.8)
    a1.plot([-5.55, -5.55, 5.55, 5.55], [0, 83.8, 83.8, 0], color=INK, ls="--", lw=1)
    a1.text(0, 89, "bounding\ncylinder", ha="center", va="bottom", color=INK, fontsize=11.5)
    a1.set_xlim(-9, 9); a1.set_ylim(0, 104); a1.set_xlabel("m"); a1.set_ylabel("height (m)")
    a1.set_title("Form factor F ≈ 0.18", color=INK, fontsize=12.5)
    F = 1486.6 / (np.pi / 4 * 11.1**2 * 83.8)
    d = np.linspace(10.8, 11.4, 120); h = np.linspace(81, 87, 120); DD, HH = np.meshgrid(d, h)
    cs = a2.contour(DD, HH, F * np.pi / 4 * DD**2 * HH, levels=[1400, 1460, 1520, 1580], colors=TEAL, linewidths=1.2)
    a2.clabel(cs, fmt="%d", fontsize=11.5, manual=[(10.82, 83.1), (11.05, 83.1), (11.02, 86.8), (11.23, 86.8)])
    a2.plot(11.1, 83.8, "o", color=ACC)
    a2.annotate("(11.1, 83.8)", xy=(11.1, 83.8), xytext=(10.75, 84.6), color=ACC, fontsize=11.5,
                va="center", ha="left", arrowprops=dict(arrowstyle="-", color=ACC, lw=0.8),
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    a2.plot(11.0, 85.0, "s", color=INK)
    a2.annotate("(11.0, 85.0)", xy=(11.0, 85.0), xytext=(11.50, 84.7), color=INK, fontsize=11.5,
                va="center", ha="right", arrowprops=dict(arrowstyle="-", color=INK, lw=0.8),
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    a2.set_xlabel("base diameter d (m)"); a2.set_ylabel("height h (m)")
    a2.set_title("Level curves of V (m³)", color=INK, fontsize=12.5)
    a2.set_xlim(10.72, 11.52); a2.set_ylim(80.6, 87.6)
    a2.set_xticks([10.8, 11.0, 11.2, 11.4]); a2.set_yticks([81, 83, 85, 87])
    save(f, "w05-p1")

@fig("w05-p2")
def _():
    f, ax = plt.subplots(figsize=(7.2, 4.4), constrained_layout=True)
    L = np.linspace(66, 68, 200); T = np.linspace(16.35, 16.6, 200); LL, TT = np.meshgrid(L, T)
    cs = ax.contour(LL, TT, 4 * np.pi**2 * LL / TT**2, levels=[9.5, 9.6, 9.7, 9.8, 9.9, 10.0], colors=TEAL, linewidths=1.1)
    ax.clabel(cs, fmt="%.1f", fontsize=11.5, manual=[(66.1, 16.575), (67.0, 16.605), (66.0, 16.395),
                                                     (66.5, 16.367), (67.8, 16.443), (68.1, 16.395)])
    ax.add_patch(Rectangle((66.5, 16.45), 1.0, 0.1, fill=False, edgecolor=ACC, lw=1.6, ls="--"))
    ax.plot(67, 16.5, "o", color=ACC)
    ax.annotate("published\n(67 m, 16.5 s)", xy=(67, 16.5), xytext=(67.85, 16.582), color=ACC, fontsize=11.5,
                va="center", ha="center", arrowprops=dict(arrowstyle="->", color=ACC, lw=0.9),
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    ax.plot(67, 16.42, "s", color=INK)
    ax.annotate("T = 16.42 s", xy=(67, 16.42), xytext=(65.95, 16.305), color=INK, fontsize=11.5,
                va="center", ha="left", arrowprops=dict(arrowstyle="->", color=INK, lw=0.9),
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    ax.set_xlabel("wire length L (m)"); ax.set_ylabel("period T (s)")
    ax.set_xlim(65.9, 68.3); ax.set_ylim(16.27, 16.63)
    ax.set_xticks([66, 66.5, 67, 67.5, 68]); ax.set_yticks([16.35, 16.45, 16.55])
    save(f, "w05-p2")

@fig("w05-p3")
def _():
    f, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 4.0), gridspec_kw={"width_ratios": [1, 1.15]},
                               constrained_layout=True)
    pos = {"V": (0.5, 0.92), "T": (0.2, 0.62), "p": (0.8, 0.62), "h": (0.5, 0.32), "t": (0.5, 0.05)}
    for k_, (px, py) in pos.items():
        a1.text(px, py, f"${k_}$", ha="center", va="center", fontsize=15, color=INK,
                bbox=dict(boxstyle="circle", fc=LIGHT, ec=TEAL))
    for a_, b_, lab, at, ha in (("V", "T", r"$\partial V/\partial T$", (0.31, 0.80), "right"),
                                ("V", "p", r"$\partial V/\partial p$", (0.69, 0.80), "left"),
                                ("p", "T", r"$dp/dT$", (0.5, 0.665), "center"),
                                ("T", "h", r"$dT/dh$", (0.31, 0.44), "right"), ("h", "t", r"$dh/dt$", (0.54, 0.19), "left")):
        a1.annotate("", pos[b_], pos[a_], arrowprops=dict(arrowstyle="-|>", color=MUTED, shrinkA=14, shrinkB=14))
        a1.text(*at, lab, color=TEAL, fontsize=11.5, ha=ha, va="center")
    a1.axis("off"); a1.set_xlim(0, 1); a1.set_ylim(-0.06, 1.04); a1.set_title("Tree diagram", color=INK, fontsize=12.5)
    h = np.linspace(0, 11000, 200); T = 15.04 - 0.00649 * h; p = 101.29 * ((T + 273.1) / 288.08)**5.256
    ratio = (T + 273.1) / 288.14 * (p[0] / p)
    a2.plot(h / 1000, ratio, color=INK, lw=2); s0 = 0.050820 / 1.76715 / 0.3
    a2.plot([0, 3], [1, 1 + s0 * 3], color=ACC, ls="--", lw=1.3)
    a2.text(3.6, 1.05, "slope at release", color=ACC, fontsize=11.5, va="center", ha="left")
    a2.set_xlabel("altitude h (km)"); a2.set_ylabel(r"volume ratio $V/V_0$")
    a2.set_title("Model balloon in the troposphere", color=INK, fontsize=12.5)
    a2.set_xlim(0, 11.6); a2.set_ylim(0.8, 3.7)
    save(f, "w05-p3")

# ------------------------------------------------------------------ Week 6
@fig("w06-p1")
def _():
    f, ax = plt.subplots(figsize=(6.4, 4.9), constrained_layout=True)
    x = np.linspace(-5, 5, 300); X, Y = np.meshgrid(x, x)
    Hh = 400 + 2118 * np.exp(-(X**2 + Y**2) / 8)
    cs = ax.contour(X, Y, Hh, levels=[600, 1000, 1500, 2000], colors=TEAL, linewidths=1.2)
    ax.clabel(cs, fmt="%d", fontsize=11.5, inline_spacing=12,
              manual=[(3.07, -3.07), (-2.25, -2.25), (1.62, -1.62), (0, -1.5)])
    ax.plot(0, 0, "^", color=INK, ms=9)
    ax.text(0, -0.55, "summit", color=INK, fontsize=11.5, ha="center", va="center")
    ax.plot(1, 2, "o", color=ACC)
    ax.annotate("lodge", xy=(1, 2), xytext=(1.32, 2.42), color=ACC, fontsize=11.5, ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color=ACC, lw=0.8),
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
    g = np.array([-283.42, -566.84]) / 633.75 * 1.5; arrow(ax, (1, 2), (1 + g[0], 2 + g[1]), ACC)
    ax.text(0.90, 0.50, r"$\nabla h$", color=ACC, fontsize=13, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.8))
    arrow(ax, (1, 2), (-0.2, 2), INK, lw=1.6)
    ax.text(-0.3, 1.92, "west", color=INK, fontsize=11.5, ha="right", va="center", bbox=dict(boxstyle="round,pad=0.08", fc="white", ec="none"))
    t = np.array([2, -1]) / np.sqrt(5)
    ax.plot([1 - t[0] * 1.3, 1 + t[0] * 1.3], [2 - t[1] * 1.3, 2 + t[1] * 1.3], color=GOLD, ls="--", lw=1.4)
    ax.text(2.32, 1.30, "level", color=GOLD, fontsize=11.5, bbox=dict(boxstyle="round,pad=0.08", fc="white", ec="none"))
    ax.set_aspect("equal"); ax.set_xlabel("x (km east)"); ax.set_ylabel("y (km north)")
    ax.set_xlim(-5.2, 5.2); ax.set_ylim(-5.2, 5.2)
    ax.set_title("Elevation h (m)", color=INK, fontsize=12.5)
    save(f, "w06-p1")

@fig("w06-p2")
def _():
    f, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.9), gridspec_kw={"width_ratios": [1, 1.1]},
                               constrained_layout=True)
    x = np.linspace(-110, 110, 300); X, Y = np.meshgrid(x, x); Pp = 1010 - 140 * np.exp(-(X**2 + Y**2) / 2500)
    cs = a1.contour(X, Y, Pp, levels=[880, 920, 960, 1000], colors=TEAL, linewidths=1.1)
    a1.clabel(cs, fmt="%d", fontsize=11.5, manual=[(0, 13.6), (33.2, 0), (0, -50.7), (-57.4, 57.4)])
    a1.plot(0, 0, "x", color=INK); a1.plot(40, 30, "o", color=ACC)
    a1.annotate("ship", xy=(40, 30), xytext=(47, 14), color=ACC, fontsize=11.5, ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color=ACC, lw=0.8),
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
    arrow(a1, (40, 30), (40 + 1.648 * 18, 30 + 1.236 * 18), ACC)
    a1.text(76, 58, r"$\nabla p$", color=ACC, fontsize=12.5, ha="left", va="center")
    arrow(a1, (40, 30), (5, 30), INK, lw=1.5)
    a1.text(-27, 36, "west", color=INK, fontsize=11.5, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
    a1.set_aspect("equal"); a1.set_xlabel("x (km east of the eye)"); a1.set_ylabel("y (km north)")
    a1.set_title("Contours of pressure (hPa)", color=INK, fontsize=12.5)
    a1.set_xlim(-115, 115); a1.set_ylim(-115, 115)
    a1.set_xticks([-100, -50, 0, 50, 100]); a1.set_yticks([-100, -50, 0, 50, 100])
    rr = np.linspace(0, 150, 300); a2.plot(rr, 1010 - 140 * np.exp(-rr**2 / 2500), color=INK, lw=2)
    sl = 0.112 * 50 * np.exp(-1)
    a2.plot([30, 70], [1010 - 140 * np.exp(-1) + sl * (-20), 1010 - 140 * np.exp(-1) + sl * 20],
            color=ACC, lw=1.4, ls="--")
    a2.plot(50, 1010 - 140 * np.exp(-1), "o", color=ACC)
    a2.axhline(870, color=MUTED, lw=0.8, ls=":")
    a2.text(87, 880, "870 hPa (eye)", color=MUTED, fontsize=11.5, va="bottom", ha="left")
    a2.set_xlabel("distance from the eye (km)"); a2.set_ylabel("pressure (hPa)")
    a2.set_title("Pressure bowl", color=INK, fontsize=12.5)
    a2.set_xlim(0, 150); a2.set_ylim(850, 1030)
    a2.set_xticks([0, 50, 100, 150]); a2.set_yticks([850, 900, 950, 1000])
    save(f, "w06-p2")

@fig("w06-p3")
def _():
    f, ax = plt.subplots(figsize=(7.2, 4.8), constrained_layout=True)
    x = np.linspace(0, 3, 200); y = np.linspace(-0.5, 2.5, 200); X, Y = np.meshgrid(x, y)
    cs = ax.contour(X, Y, 27 + 2 * X + 0.3 * Y**2, levels=[29, 30, 31], colors=TEAL, linewidths=1.3)
    ax.clabel(cs, fmt="%d °C", fontsize=11.5)
    ax.plot(1.5, 1, "o", color=INK)
    ax.annotate("cell (1.5, 1)", xy=(1.5, 1), xytext=(2.15, 0.36), color=INK, fontsize=11.5,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", color=INK, lw=0.8))
    g = np.array([2, 0.6]) / np.linalg.norm([2, 0.6]) * 0.8
    arrow(ax, (1.5, 1), (1.5 + g[0], 1 + g[1]), ACC)
    ax.text(2.42, 1.38, r"$\nabla T$", color=ACC, fontsize=12.5, ha="left", va="center")
    v = np.array([0.5, np.sqrt(3) / 2]) * 0.8; arrow(ax, (1.5, 1), (1.5 + v[0], 1 + v[1]), INK, lw=1.6)
    ax.text(2.05, 1.86, r"$\mathbf{v}$ at $60^\circ$", color=INK, fontsize=11.5, ha="left", va="center")
    t = np.array([0.6, -2]) / np.linalg.norm([0.6, -2]) * 0.7
    ax.plot([1.5 - t[0], 1.5 + t[0]], [1 - t[1], 1 + t[1]], color=GOLD, ls="--")
    ax.annotate("no change", xy=(1.68, 0.32), xytext=(2.18, 0.10), color=GOLD, fontsize=11.5,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", color=GOLD, lw=0.8))
    ax.set_aspect("equal"); ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm)")
    ax.set_xlim(-0.05, 3.0); ax.set_ylim(-0.5, 2.5)
    ax.set_xticks([0, 1, 2, 3]); ax.set_yticks([-0.5, 0.5, 1.5, 2.5])
    save(f, "w06-p3")

# ------------------------------------------------------------------ Week 7
@fig("w07-p1")
def _():
    t = np.array([0, 5, 10, 15, 20]); C = np.array([368.96, 378.98, 388.76, 399.65, 412.44]); m, b = 2.1526, 368.232
    f, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.9), gridspec_kw={"width_ratios": [1.2, 1]},
                               constrained_layout=True)
    tt = np.linspace(0, 25, 50); a1.plot(2000 + tt, m * tt + b, color=TEAL, lw=1.8, label="least-squares line")
    for ti, ci in zip(t, C):
        a1.plot([2000 + ti, 2000 + ti], [ci, m * ti + b], color=ACC, lw=1.2)
    a1.plot(2000 + t, C, "o", color=INK, label="NOAA global mean")
    a1.plot(2023, 419.31, "D", color=GOLD, label="2023 (published)")
    a1.set_xlabel("year"); a1.set_ylabel("CO₂ (ppm)")
    a1.set_xlim(1998.5, 2025.5); a1.set_ylim(360, 432)
    a1.set_xticks([2000, 2005, 2010, 2015, 2020, 2025])
    a1.legend(frameon=False, fontsize=11.5, loc="upper left")
    mm = np.linspace(1.6, 2.7, 200); bb = np.linspace(361, 376, 200); M, B = np.meshgrid(mm, bb)
    E = sum((M * ti + B - ci)**2 for ti, ci in zip(t, C))
    cs = a2.contour(M, B, E, levels=[5, 20, 60, 150, 300], colors=TEAL, linewidths=1.1)
    a2.clabel(cs, fmt="%d", fontsize=11.5,
              manual=[(2.153, 367.23), (2.153, 370.4), (2.62, 363.2), (1.78, 373.8), (2.42, 375.4)])
    a2.plot(m, b, "o", color=ACC)
    a2.annotate("minimum", xy=(m, b), xytext=(2.34, 366.4), color=ACC, fontsize=11.5, ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color=ACC, lw=0.8),
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.8))
    a2.set_xlabel("slope m (ppm/yr)"); a2.set_ylabel("intercept b (ppm)")
    a2.set_title("Level curves of E (ppm²)", color=INK, fontsize=12.5)
    a2.set_xlim(1.58, 2.72); a2.set_ylim(360.5, 376.5)
    save(f, "w07-p1")

@fig("w07-p2")
def _():
    f, ax = plt.subplots(figsize=(6.4, 4.8), constrained_layout=True)
    x = np.linspace(-1.6, 1.6, 300); y = np.linspace(-1.1, 1.1, 300); X, Y = np.meshgrid(x, y)
    F = 2.021 + 2.186 * (2 * X**2 - X**4) - 1.5 * Y**2
    ax.contourf(X, Y, F, levels=np.arange(-1, 4.6, 0.25), cmap="Greens", alpha=0.45)
    ax.contour(X, Y, F, levels=[1.5, 2.021, 2.5, 3.0, 3.5, 4.0], colors=TEAL, linewidths=1)
    ax.plot([-1, 1], [0, 0], "^", color=INK, ms=9)
    ax.text(-1.52, -0.34, "Mauna Loa", color=INK, fontsize=11.5)
    ax.text(0.70, -0.34, "Mauna Kea", color=INK, fontsize=11.5)
    ax.plot(0, 0, "o", color=ACC, ms=7)
    ax.text(0.08, -0.26, "saddle", color=ACC, fontsize=11.5,
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.8))
    ax.plot([0, 0], [-1.1, 1.1], color=INK, lw=2.2, ls="-", alpha=0.7)
    ax.text(0.06, 0.94, "road", color=INK, fontsize=11.5,
            bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.75))
    ax.plot([-1.6, 1.6], [0, 0], color=GOLD, lw=1, ls="--")
    ax.plot([1 / np.sqrt(3), -1 / np.sqrt(3)], [0, 0], "s", color=GOLD, ms=6)
    ax.text(0.50, 0.12, "steepest ridge", color="#7a5a14", fontsize=11.5,
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
    ax.set_xlabel("x (along the ridge, 1 unit = 20 km)"); ax.set_ylabel("y (across)")
    ax.set_aspect("equal")
    ax.set_xlim(-1.62, 1.62); ax.set_ylim(-1.12, 1.12)
    save(f, "w07-p2")

@fig("w07-p3")
def _():
    f, (a1, a2) = plt.subplots(1, 2, figsize=(7.3, 4.0), gridspec_kw={"width_ratios": [1, 1.15]},
                               constrained_layout=True)
    yv, mv, A = 30, 2, 3000; wv = A / yv - mv * yv
    a1.add_patch(Polygon([[-wv / 2 - mv * yv, yv], [-wv / 2, 0], [wv / 2, 0], [wv / 2 + mv * yv, yv]],
                         closed=True, fc="#cfe3ef", ec=INK, lw=1.6))
    a1.annotate("", (wv / 2, -2.5), (-wv / 2, -2.5), arrowprops=dict(arrowstyle="<->", color=INK))
    a1.text(0, -8.5, "bottom width w", ha="center", va="center", color=INK, fontsize=11.5)
    a1.annotate("", (wv / 2 + mv * yv + 4, yv), (wv / 2 + mv * yv + 4, 0),
                arrowprops=dict(arrowstyle="<->", color=INK))
    a1.text(90, 16, "depth\ny", color=INK, fontsize=11.5, va="center", ha="left")
    a1.text(-52, 8.0, "side\n" + r"$y\sqrt{1+m^2}$", color=ACC, fontsize=11.5, va="center", ha="right")
    a1.set_xlim(-128, 128); a1.set_ylim(-14, 37); a1.axis("off")
    a1.set_title("Typical section (40 ft base, 30 ft deep)", color=INK, fontsize=12.5)
    y = np.linspace(25, 35, 200); m = np.linspace(2, 2.4, 200); Y, M = np.meshgrid(y, m)
    P = A / Y - M * Y + 2 * Y * np.sqrt(1 + M**2)
    cs = a2.contour(Y, M, P, levels=[176, 180, 184, 188], colors=TEAL, linewidths=1.1)
    a2.clabel(cs, fmt="%d", fontsize=11.5, manual=[(34.0, 2.02), (29.3, 2.2), (26.2, 2.21), (25.7, 2.34)])
    a2.plot(34.84, 2, "o", color=ACC, clip_on=False, zorder=5)
    a2.plot(25, 2.4, "s", color=INK, clip_on=False, zorder=5)
    a2.plot(30, 2, "D", color=GOLD, clip_on=False, zorder=5)
    a2.annotate("min 172.24", xy=(34.84, 2), xytext=(33.4, 1.93), color=ACC, fontsize=11.5,
                ha="center", va="top", arrowprops=dict(arrowstyle="-", color=ACC, lw=0.8))
    a2.annotate("max 190", xy=(25, 2.4), xytext=(25.5, 2.455), color=INK, fontsize=11.5,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", color=INK, lw=0.8))
    a2.annotate("typical", xy=(30, 2), xytext=(28.4, 1.93), color=GOLD, fontsize=11.5,
                ha="center", va="top", arrowprops=dict(arrowstyle="-", color=GOLD, lw=0.8))
    a2.set_xlabel("depth y (ft)"); a2.set_ylabel("side slope m")
    a2.set_title("Wetted perimeter P (ft)", color=INK, fontsize=12.5)
    a2.set_xlim(23.8, 36.0); a2.set_ylim(1.86, 2.52)
    a2.set_xticks([25, 30, 35]); a2.set_yticks([2.0, 2.2, 2.4])
    save(f, "w07-p3")

# ------------------------------------------------------------------ Week 8
@fig("w08-p1")
def _():
    f, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 4.0), gridspec_kw={"width_ratios": [1, 1.1]},
                               constrained_layout=True)
    L, W, H = 36, 18, 18; dx, dy = 0.5 * W, 0.35 * W
    front = np.array([[0, 0], [L, 0], [L, H], [0, H]]); a1.add_patch(Polygon(front, fc="#efe3cf", ec=INK))
    a1.add_patch(Polygon([[L, 0], [L + dx, dy], [L + dx, H + dy], [L, H]], fc="#e2d2b8", ec=INK))
    a1.add_patch(Polygon([[0, H], [L, H], [L + dx, H + dy], [dx, H + dy]], fc="#f6eddc", ec=INK))
    a1.plot([L * 0.62, L * 0.62, L * 0.62 + dx, L * 0.62 + dx, L * 0.62], [0, H, H + dy, dy, 0],
            color=ACC, ls="--", lw=1.6)
    a1.text(L * 0.62 + dx / 2, 25.8, "girth\n2W + 2H = 72 in", ha="center", va="bottom", color=ACC, fontsize=11.5)
    a1.text(L / 2, -4.0, "length L = 36 in", ha="center", va="center", color=INK, fontsize=11.5)
    a1.set_xlim(-3, 50); a1.set_ylim(-8, 32); a1.set_aspect("equal"); a1.axis("off")
    a1.set_title("Best box: 36 × 18 × 18 in", color=INK, fontsize=12.5)
    Wg = np.linspace(2, 26, 200); a2.plot(Wg, 108 - 4 * Wg, color=ACC, lw=2)
    Wm, Lm = np.meshgrid(np.linspace(2, 26, 200), np.linspace(2, 100, 200))
    cs = a2.contour(Wm, Lm, Lm * Wm**2, levels=[4000, 8000, 11664, 16000], colors=TEAL, linewidths=1.1)
    labs = a2.clabel(cs, fmt="%d", fontsize=11.5, inline_spacing=8,
                     manual=[(22.0, 8.26), (18.0, 24.69), (23.5, 21.12), (21.0, 36.28)])
    for t in labs:
        t.set_bbox(dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.9))
    a2.plot(18, 36, "o", color=INK)
    a2.annotate("best box\n(18, 36)", xy=(18, 36), xytext=(22.8, 74.0), color=INK, fontsize=11.5,
                ha="center", va="center", arrowprops=dict(arrowstyle="-", color=INK, lw=0.8),
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    a2.text(0.8, 105.5, r"constraint $L+4W=108$", color=ACC, fontsize=11.5, ha="left", va="center")
    a2.set_xlabel("W = H (in)"); a2.set_ylabel("L (in)")
    a2.set_xlim(0, 28); a2.set_ylim(0, 109.5)
    a2.set_xticks([0, 5, 10, 15, 20, 25]); a2.set_yticks([0, 20, 40, 60, 80, 100])
    a2.set_title("Level curves of V = LW²", color=INK, fontsize=12.5)
    save(f, "w08-p1")

@fig("w08-p2")
def _():
    f, ax = plt.subplots(figsize=(6.4, 4.6), constrained_layout=True)
    a, b = 1.0, 0.8
    th = np.linspace(0, 2 * np.pi, 300); ax.plot(a * np.cos(th), b * np.sin(th), color=INK, lw=1.8)
    ax.plot([-1.3, 1.6], [0, 0], color=MUTED, lw=0.8); ax.plot([0, 0], [-1, 1.05], color=MUTED, lw=0.8)
    for phd, col in ((8, ACC), (40, TEAL)):
        ph = np.radians(phd); den = np.sqrt(a**2 * np.cos(ph)**2 + b**2 * np.sin(ph)**2)
        X, Z = a**2 * np.cos(ph) / den, b**2 * np.sin(ph) / den
        ax.plot(X, Z, "o", color=col); arrow(ax, (X, Z), (X + 0.35 * np.cos(ph), Z + 0.35 * np.sin(ph)), col)
        ax.plot([0, X], [0, Z], color=col, ls=":", lw=1.2)
        tvec = np.array([-np.sin(ph), np.cos(ph)])
        ax.plot([X - 0.6 * tvec[0], X + 0.6 * tvec[0]], [Z - 0.6 * tvec[1], Z + 0.6 * tvec[1]],
                color=col, lw=1, ls="--")
        ax.text(X + 0.38 * np.cos(ph) + 0.03, Z + 0.38 * np.sin(ph), f"normal at\nlatitude {phd}°",
                color=col, fontsize=11.5, va="center", ha="left")
    ax.text(0.05, 1.09, "pole", color=MUTED, fontsize=11.5)
    ax.text(1.48, -0.22, "equator", color=MUTED, fontsize=11.5, va="center", ha="left")
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-1.4, 2.25); ax.set_ylim(-1.02, 1.30)
    save(f, "w08-p2")

@fig("w08-p3")
def _():
    f, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 4.0), constrained_layout=True)
    r = np.linspace(2.2, 6, 300)
    a1.plot(r, 330 / (np.pi * r**2), color=ACC, lw=2)
    R, Hh = np.meshgrid(np.linspace(2.2, 6, 200), np.linspace(2, 22, 200))
    cs = a1.contour(R, Hh, 2 * np.pi * R**2 + 2 * np.pi * R * Hh, levels=[240, 264.36, 300, 350],
                    colors=TEAL, linewidths=1.1)
    labs = a1.clabel(cs, fmt="%.0f", fontsize=11.5, inline_spacing=8,
                     manual=[(2.8, 8.84), (2.48, 14.50), (3.5, 10.14), (3.1, 14.8)])
    for t in labs:
        t.set_bbox(dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9))
    rs = (330 / (2 * np.pi))**(1 / 3); a1.plot(rs, 2 * rs, "o", color=INK)
    a1.annotate("h = 2r", xy=(rs, 2 * rs), xytext=(4.15, 8.9), color=INK, fontsize=11.5,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", color=INK, lw=0.8),
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    a1.plot(3.3, 330 / (np.pi * 3.3**2), "D", color=GOLD)
    a1.annotate("6.6 cm wide", xy=(3.3, 330 / (np.pi * 3.3**2)), xytext=(4.55, 13.2), color=GOLD, fontsize=11.5,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", color=GOLD, lw=0.8),
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    a1.text(3.55, 0.85, r"constraint $\pi r^2 h=330$", color=ACC, fontsize=11.5, ha="left", va="center")
    a1.set_xlabel("radius r (cm)"); a1.set_ylabel("height h (cm)")
    a1.set_xlim(2.2, 6.2); a1.set_ylim(0, 23)
    d = np.linspace(4.5, 11, 300); A = 2 * np.pi * (d / 2)**2 + 2 * 330 / (d / 2)
    a2.plot(d, A, color=INK, lw=2); a2.plot(2 * rs, 6 * np.pi * rs**2, "o", color=INK)
    a2.plot(6.6, 268.42, "D", color=GOLD)
    a2.annotate("264.4", xy=(2 * rs, 6 * np.pi * rs**2), xytext=(7.9, 307), color=INK, fontsize=11.5,
                ha="center", va="center", arrowprops=dict(arrowstyle="-", color=INK, lw=0.8),
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
    a2.annotate("268.4", xy=(6.6, 268.42), xytext=(5.25, 267.5), color=GOLD, fontsize=11.5,
                ha="center", va="center", arrowprops=dict(arrowstyle="-", color=GOLD, lw=0.8))
    a2.set_xlabel("diameter d (cm)"); a2.set_ylabel("surface area (cm²)")
    a2.set_title("Area along the constraint", color=INK, fontsize=12.5)
    a2.set_xlim(4.4, 11.2); a2.set_ylim(255, 335)
    a2.set_xticks([6, 8, 10]); a2.set_yticks([270, 300, 330])
    save(f, "w08-p3")

# ------------------------------------------------------------------ Week 9
@fig("w09-p1")
def _():
    f, ax = plt.subplots(figsize=(7.4, 3.9), constrained_layout=True)
    x = np.linspace(0, 10, 300); y = np.linspace(0, 5, 200); X, Y = np.meshgrid(x, y)
    Rr = 3800 + 120 * X + 96 * Y * (5 - Y)
    im = ax.contourf(X, Y, Rr, levels=np.arange(3800, 5700, 100), cmap="Greens", vmin=3800, vmax=6800)  # pale enough for dark labels
    cb = f.colorbar(im, ax=ax, shrink=0.9, aspect=22); cb.set_label("stems per ha")
    cb.ax.tick_params(labelsize=11.5)
    cs = ax.contour(X, Y, Rr, levels=[4200, 4600, 5000, 5400], colors=INK, linewidths=0.9)
    ax.clabel(cs, fmt="%d", fontsize=11.5, manual=[(2.2, 0.3), (3.98, 4.2), (6.8, 1.0), (8.8, 3.6)])
    ax.axvline(5, color=ACC, lw=2); ax.plot([2.5, 7.5], [2.5, 2.5], "o", color=ACC, mec="white")
    ax.annotate("(2.5, 2.5)", xy=(2.5, 2.5), xytext=(1.85, 1.95), color=ACC, fontsize=11.5,
                ha="center", va="center", arrowprops=dict(arrowstyle="-", color=ACC, lw=0.8),
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
    ax.annotate("(7.5, 2.5)", xy=(7.5, 2.5), xytext=(8.15, 2.05), color=ACC, fontsize=11.5,
                ha="center", va="center", arrowprops=dict(arrowstyle="-", color=ACC, lw=0.8),
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
    ax.set_xlabel("x (in 100 m, east)"); ax.set_ylabel("y (in 100 m, north)"); ax.set_aspect("equal")
    ax.set_xlim(0, 10); ax.set_ylim(0, 5)
    ax.set_xticks([0, 2, 4, 6, 8, 10]); ax.set_yticks([0, 1, 2, 3, 4, 5])
    save(f, "w09-p1")

@fig("w09-p2")
def _():
    f, ax = plt.subplots(figsize=(6.8, 4.9), constrained_layout=True)
    ax.add_patch(Polygon([[0, 0], [-120, 160], [120, 160]], fc="#e9f0d8", ec=INK, lw=1.6))
    ax.add_patch(Polygon([[-105, 140], [105, 140], [120, 160], [-120, 160]], fc="#cfe3ef", ec=TEAL, lw=1))
    ax.text(0, 150, "within 20 km of the coast", ha="center", va="center", color=TEAL, fontsize=11.5)
    ax.plot([-0.75 * 80, 0.75 * 80], [80, 80], color=ACC, lw=2)
    ax.text(63, 70, r"slice $\frac{3}{2}y$", color=ACC, fontsize=11.5, ha="left", va="center")
    for xv in (-105, 105):
        ax.plot([xv, xv], [130, 166], color=GOLD, ls="--", lw=1.2)
    ax.annotate("split at |x| = 105", xy=(105, 130), xytext=(152, 36), color=GOLD, fontsize=11.5,
                ha="right", va="center", arrowprops=dict(arrowstyle="-", color=GOLD, lw=0.9))
    ax.plot(0, 0, "o", color=INK); ax.text(5, -8, "Cairo (apex)", color=INK, fontsize=11.5, ha="left", va="center")
    ax.text(-125, 173, "Alexandria", color=INK, fontsize=11.5, ha="left", va="center")
    ax.text(125, 173, "Port Said", color=INK, fontsize=11.5, ha="right", va="center")
    ax.text(0, 173, "Mediterranean coast, y = 160", ha="center", va="center", color=MUTED, fontsize=11.5)
    ax.set_xlim(-140, 158); ax.set_ylim(-20, 186); ax.set_aspect("equal")
    ax.set_xlabel("x (km)"); ax.set_ylabel("y (km north of Cairo)")
    ax.set_xticks([-120, -60, 0, 60, 120]); ax.set_yticks([0, 60, 120, 160])
    save(f, "w09-p2")

@fig("w09-p3")
def _():
    f, ax = plt.subplots(figsize=(7.2, 4.2), constrained_layout=True)
    R, D = np.sqrt(54 / np.pi), 592; r = np.linspace(0, R, 300)
    ax.plot(r, -D * (1 - r**2 / R**2), color=TEAL, lw=2, label=r"paraboloid $d_1$")
    ax.plot(r, -D * (1 - r**3 / R**3), color=ACC, lw=2, ls="--", label=r"steeper walls $d_2$")
    ax.plot(-r, -D * (1 - r**2 / R**2), color=TEAL, lw=2); ax.plot(-r, -D * (1 - r**3 / R**3), color=ACC, lw=2, ls="--")
    ax.axhline(0, color=INK, lw=1); ax.axhline(-350, color=MUTED, lw=0.8, ls=":")
    ax.text(0, -332, "NPS average depth 350 m", color=MUTED, fontsize=11.5, ha="center", va="bottom")
    ax.set_xlabel("distance from the center r (km)"); ax.set_ylabel("depth (m)")
    ax.legend(frameon=False, loc="upper center", ncol=2, fontsize=11.5)
    ax.set_title("Model bowls (R ≈ 4.15 km)", color=INK, fontsize=12.5)
    ax.set_xlim(-4.4, 4.4); ax.set_ylim(-620, 120)
    ax.set_xticks([-4, -2, 0, 2, 4]); ax.set_yticks([-600, -400, -200, 0])
    save(f, "w09-p3")

# ------------------------------------------------------------------ Week 10
@fig("w10-p1")
def _():
    f, ax = plt.subplots(figsize=(6.8, 4.9), constrained_layout=True)
    R = 300; x = np.linspace(-250, 250, 400)
    ax.plot(x, R - np.sqrt(R**2 - x**2), color=INK, lw=2.4)
    xc = np.linspace(-150, 150, 200); ax.plot(xc, R - np.sqrt(R**2 - xc**2), color=ACC, lw=4, alpha=0.8)
    th = np.linspace(-np.pi / 2 - 1.1, -np.pi / 2 + 1.1, 200)
    ax.plot(R * np.cos(th), R + R * np.sin(th), color=MUTED, ls=":", lw=1)
    ax.plot(0, 300, "+", color=INK, ms=10)
    ax.text(14, 292, "sphere’s center", color=INK, fontsize=11.5, ha="left", va="center")
    ax.plot([-250, 250], [134.17, 134.17], color=TEAL, ls="--", lw=1.2)
    ax.text(-238, 162, "flat disk, 500 m across", color=TEAL, fontsize=11.5, ha="left", va="center")
    ax.annotate("", (262, 134.17), (262, 0), arrowprops=dict(arrowstyle="<->", color=INK))
    ax.text(270, 67, "134 m", color=INK, fontsize=11.5, ha="left", va="center")
    ax.text(0, 55, "central 300 m", color=ACC, fontsize=11.5, ha="center", va="center")
    ax.set_aspect("equal"); ax.set_xlabel("horizontal distance (m)"); ax.set_ylabel("height (m)")
    ax.set_xlim(-275, 365); ax.set_ylim(-25, 335)
    ax.set_xticks([-250, -125, 0, 125, 250]); ax.set_yticks([0, 100, 200, 300])
    save(f, "w10-p1")

@fig("w10-p2")
def _():
    f, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.9), gridspec_kw={"width_ratios": [1.2, 1]},
                               constrained_layout=True)
    s = np.linspace(0, 40, 300); a1.plot(s, 1.217 * np.exp(-s / 8.5), color=INK, lw=2)
    ss = np.linspace(0, 11, 100); a1.fill_between(ss, 0, 1.217 * np.exp(-ss / 8.5), color=LIGHT)
    a1.axvline(8.5, color=ACC, ls="--", lw=1)
    a1.text(9.2, 0.84, "8.5 km: density divided by e", color=ACC, fontsize=11.5, va="center", ha="left")
    a1.annotate("below 11 km:\n73% of the mass", xy=(6.5, 0.12), xytext=(16.5, 0.50), color=TEAL,
                fontsize=11.5, va="center", ha="left", arrowprops=dict(arrowstyle="-", color=TEAL, lw=0.8))
    a1.set_xlabel("height above the surface (km)"); a1.set_ylabel("density (kg/m³)")
    a1.set_xlim(0, 40); a1.set_ylim(0, 1.35)
    a1.set_xticks([0, 10, 20, 30, 40])
    a2.add_patch(Wedge((0, 0), 1.0, 40, 80, width=0.18, fc="#dbe8f2", ec=INK))
    a2.add_patch(Wedge((0, 0), 0.82, 40, 80, fc="#e9f0d8", ec=INK))
    ph1, ph2 = np.radians(55), np.radians(62); r1, r2 = 0.86, 0.95
    box = [[r1 * np.cos(ph1), r1 * np.sin(ph1)], [r2 * np.cos(ph1), r2 * np.sin(ph1)],
           [r2 * np.cos(ph2), r2 * np.sin(ph2)], [r1 * np.cos(ph2), r1 * np.sin(ph2)]]
    a2.add_patch(Polygon(box, fc=ACC, ec=ACC, alpha=0.7))
    a2.text(-0.03, 1.14, "$dV=\\rho^2\\sin\\varphi$\n$\\times\\,d\\rho\\,d\\varphi\\,d\\theta$",
            color=ACC, fontsize=11.5, ha="left", va="center")
    a2.text(0.14, 0.27, "Earth", color=INK, fontsize=11.5, ha="left", va="center")
    a2.annotate("air shell", xy=(0.63, 0.64), xytext=(1.00, 0.68), color=TEAL, fontsize=11.5,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", color=TEAL, lw=0.8))
    a2.set_xlim(-0.05, 1.50); a2.set_ylim(0, 1.32); a2.set_aspect("equal"); a2.axis("off")
    save(f, "w10-p2")

@fig("w10-p3")
def _():
    f, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.9), gridspec_kw={"width_ratios": [0.7, 1.3]},
                               constrained_layout=True)
    a1.add_patch(Circle((0, 0), 1, fc=LIGHT, ec=INK)); th1, th2, r1, r2 = 0.5, 0.7, 0.6, 0.75
    a1.add_patch(Wedge((0, 0), r2, np.degrees(th1), np.degrees(th2), width=r2 - r1, fc=ACC, ec=ACC))
    a1.text(0, -1.30, r"unit disk: $0 \leq r \leq 1$", color=INK, fontsize=11.5, ha="center", va="center")
    a1.set_xlim(-1.15, 1.48); a1.set_ylim(-1.55, 1.15); a1.set_aspect("equal"); a1.axis("off")
    a1.annotate("", (1.42, 0), (1.0, 0), arrowprops=dict(arrowstyle="-|>", color=INK))
    a1.text(1.21, 0.10, "T", color=INK, fontsize=12.5, ha="center", va="bottom")
    a, b, ai, bi = 94.5, 78, 43.5, 27.5
    a2.add_patch(Ellipse((0, 0), 2 * a, 2 * b, fc="#efe3cf", ec=INK, lw=1.6))
    a2.add_patch(Ellipse((0, 0), 2 * ai, 2 * bi, fc="#f6f4ec", ec=INK, lw=1.4))
    th = np.linspace(th1, th2, 30)
    pts = [[a * r2 * np.cos(t), b * r2 * np.sin(t)] for t in th] + [[a * r1 * np.cos(t), b * r1 * np.sin(t)] for t in th[::-1]]
    a2.add_patch(Polygon(pts, fc=ACC, ec=ACC))
    a2.text(0, 0, "arena\n87 × 55 m", ha="center", va="center", color=INK, fontsize=11.5)
    a2.text(0, -55, "seating", ha="center", va="center", color=INK, fontsize=11.5)
    a2.text(0, 94, "outline 189 × 156 m", ha="center", va="center", color=INK, fontsize=11.5)
    a2.set_xlim(-102, 102); a2.set_ylim(-84, 108); a2.set_aspect("equal"); a2.axis("off")
    save(f, "w10-p3")

def _draw(name):
    FIGS[name]()
    return name

if __name__ == "__main__":
    names = sys.argv[1:] or sorted(FIGS)
    workers = min(len(names), os.cpu_count() or 1, 8)
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            list(pool.map(_draw, names))
    else:
        for n in names:
            _draw(n)
    print(f"Drew {len(names)} figures into {OUT}")
