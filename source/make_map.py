#!/usr/bin/env python3
"""Home-page map: Natural Earth land outlines (public domain) with one dot per located problem.

The outlines come from the Natural Earth low-resolution countries file bundled with GeoPandas 0.14
(install with `pip install --no-deps geopandas==0.14.4 pyshp`); only pyshp is imported.
"""
import sys
from pathlib import Path
import shapefile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "content"))
from importlib import import_module
from course import MAP_BOTTOM

SHP = Path(__import__("site").getsitepackages()[0]) / "geopandas/datasets/naturalearth_lowres/naturalearth_lowres.shp"
OUT = HERE.parent / "dist/assets/world-map.svg"
W, H = 1000, 500  # equirectangular, 1 degree = 2.778 px

def xy(lon, lat):
    return (lon + 180) / 360 * W, (90 - lat) / 180 * H

def main():
    r = shapefile.Reader(str(SHP))
    paths = []
    for shp in r.shapes():
        pts, parts = shp.points, list(shp.parts) + [len(shp.points)]
        for a, b in zip(parts[:-1], parts[1:]):
            ring = pts[a:b]
            if len(ring) < 3:
                continue
            d = "M" + "L".join(f"{xy(*p)[0]:.1f},{xy(*p)[1]:.1f}" for p in ring) + "Z"
            paths.append(d)
    dots = []
    for n in range(2, 11):
        wk = import_module(f"week_{n:02d}").WEEK
        for i, p in enumerate(wk["problems"], 1):
            if p.get("lat") is None:
                continue
            x, y = xy(p["lon"], p["lat"])
            dots.append(f'<a href="week-{n:02d}.html#w{n:02d}-p{i}"><title>Week {n}: {p["title"]} ({p["place"]})</title>'
                        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="#c55d40" stroke="#fffef9" stroke-width="2"/></a>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 25 {W} {H - 25 - MAP_BOTTOM}" role="img" aria-label="World map with a dot for each place the problems visit">'
           f'<rect x="0" y="0" width="{W}" height="{H}" fill="#e8f0ea"/>'
           f'<path d="{"".join(paths)}" fill="#c9d8cc" stroke="#9fb3a5" stroke-width="0.6" stroke-linejoin="round"/>'
           + "".join(dots) + "</svg>")
    OUT.write_text(svg)
    print(f"Map: {len(dots)} places, {OUT.stat().st_size//1024} KB")

if __name__ == "__main__":
    main()
