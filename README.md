# Around the World in Several Variables — Math 22 application worksheets website

Designed by [Abhinav Jha](https://abhinav_jha.codeberg.page/). Available under the [MIT License](LICENSE); bundled MathJax keeps its own license (listed in `LICENSE`). A companion to [Around the World in 80 Integrals](https://jha-abhinav.github.io/math23b-applications/) (Math 23B), built with the same design and code by following its [`PLAYBOOK_FOR_A_NEW_COURSE.md`](PLAYBOOK_FOR_A_NEW_COURSE.md).

A self-contained practice website for UCSC Math 22, *Introduction to Calculus of Several Variables*, Weeks 2–10: 27 problems in steps, 169 answer checks, hints for every check, every step worked out, one model figure and one place photograph per problem, and worksheet and solution PDFs for every week. All pages, the bundled MathJax, figures, photographs, CSV data, and PDFs are local files; there are no external fonts, scripts, API calls, accounts, or analytics.

| Week | Topic | Problems |
|---|---|---|
| 2 | Vectors, dot and cross products, planes | Stoosbahn funicular (Switzerland) · Solar panel in Santa Cruz · ISS orbital plane and Baikonur |
| 3 | Functions of two variables, level curves, limits | CDC BMI chart · Mount Fuji contours · NDVI over the Okavango Delta |
| 4 | Partial derivatives | Wind chill index (Canada) · Sound speed in seawater · Supercritical CO₂ decaffeination (Mülheim) |
| 5 | Tangent planes, differentials, chain rule | General Sherman Tree · Foucault’s pendulum (Paris) · NWS weather balloon |
| 6 | Gradient and directional derivatives | Taranaki Maunga · Typhoon Tip · E. coli in a temperature gradient |
| 7 | Critical points, second derivative test, absolute extrema | Global CO₂ least squares · Saddle Road, Hawaiʻi · California Aqueduct cross-section |
| 8 | Lagrange multipliers | USPS length-plus-girth limit · Chimborazo vs Everest · 330 ml drink can |
| 9 | Double integrals (rectangles, general regions, polar) | Barro Colorado Island forest plot · Nile Delta · Crater Lake |
| 10 | Surface area, triple integrals, change of variables | FAST radio telescope · Mass of the atmosphere · The Colosseum |

## Host on GitHub Pages

Follow [the GitHub Pages setup guide](GITHUB_PAGES.md). The included workflow validates the site and publishes only `dist/`.

## Open it locally

Open [the website](dist/index.html) in a browser, or serve it so progress is shared between pages:

```sh
python3 serve.py --open
```

## How a problem is written

A problem is one line of reasoning in four to six steps. Each step gives one idea, first as the field sees it and then in calculus. Boxes that check that same work follow at once, and then the step worked out. Nothing is asked for on paper that the page cannot check. Published values are stated once, at the top of the problem, and each question says where its data is: the published values or an earlier step. The model figure is offered for comparison only after the step that derives it. [`source/WRITING_GUIDE.md`](source/WRITING_GUIDE.md) gives the rules for the prose, and `tests/validate_site.py` enforces the ones a script can check.

Write a problem with `step(...)` and three kinds of question from `source/content/common.py`; any week module is an example.

- `matrix(...)` is a grid of boxes. `compare="rows"` accepts any nonzero multiple of a row, for steps that turn equations into a matrix; leave it out when the entries themselves matter, as after a row operation.
- `fields(...)` is one or more boxes with units. `field(..., at=points(x=[1, 2], y=[0, 3]))` asks for a formula in those letters and compares it at those values.
- `choice(...)` is for a “why” or a comparison.

What belongs to this course alone (names, home page, readings, notes) is in `source/content/course.py`. The generators, scripts, styles, and tests are the same files in the Math 21 and Math 22 repositories: change them in one, then copy them to the other.

## Student tools

Progress is stored under its own key (`math22-several-variables-v1`), so the two sites do not overwrite each other on the same `github.io` origin. Some answers are checked to a stated precision; each such box says so. Multiple-choice questions are graded by the option chosen.

## Accessibility

The site is built to WCAG 2.1, Level AA, the standard in the rule on web accessibility under Title II of the ADA. The [Accessibility](dist/accessibility.html) page tells students what that means for them.

- `tests/browser_check.py` opens every page in Chrome, reveals every hint and worked step, answers every question, and runs axe-core (WCAG 2.1 A and AA, and its best practices). It also requires MathML in every formula, a distinct spoken name for every answer box, and no sideways scrolling at 320 px or with the text spacing of WCAG 1.4.12.
- `spoken()` in `source/build.py` turns the short formulas in headings, options, and labels into words. Add a word to its table if a new label uses a new symbol; the browser check fails on names that still contain TeX.
- In a figure, keep the colors at the top of `source/make_figures.py`, which have at least 4.5:1 contrast on white, and give lines that differ in color different dashes or a label. Every figure and photograph needs `alt` text that says what it shows.
- The PDFs are tagged. `source/build_pdfs.py` gives every heading, paragraph, list, table, link, figure, and formula its tag, and `tests/check_pdfs.py` reads each file by its tags and compares it with the course text, in order. Formulas are read from `source/speech.json`. If the PDF build reports a formula without words, run `npm install --prefix source && node source/speak_math.mjs`, and look at what it wrote.
- All 18 PDFs pass the PDF/UA-1 validation of [veraPDF](https://verapdf.org) 1.30.4. `tests/check_pdfs.py` runs it too wherever the command `verapdf` is installed, or `VERAPDF` holds its path. GitHub runs the first part only. A validator cannot judge whether the words for a figure or a formula are good; a person has to.
- A script cannot judge everything. Before a term starts, have someone use a page with a screen reader (NVDA or VoiceOver).

## Source and rebuild

Everything is generated from the week modules in `source/content/` (one Python file per week plus `sources.py`):

```sh
python3 source/build_all.py   # math check, figures, map, pages, PDFs, and every validator
```

or step by step:

```sh
python3 source/validate_math.py     # every checked answer re-derived independently in SymPy, plus numbers quoted in the prose
python3 source/make_figures.py      # one model figure per problem (Matplotlib)
python3 tests/check_figures.py      # render every figure in memory; check label size and overlaps
python3 source/make_map.py          # home-page map (needs pyshp and the Natural Earth file bundled with geopandas 0.14)
python3 source/build.py             # workbook.json, dist/ pages, CSVs, DATA_SOURCES.md, SKILL_COVERAGE.md
python3 source/build_pdfs.py        # 18 tagged PDFs with LuaLaTeX, about 5 minutes (add week numbers to build only those)
python3 tests/check_pdfs.py         # read every PDF by its tags and compare it with the course text
python3 tests/check_arithmetic.py   # recompute every chain of numbers printed in the problems
python3 tests/validate_site.py && node tests/checker.test.cjs && python3 tests/browser_check.py
```

Requirements for rebuilding: Python 3 with SymPy, NumPy, Matplotlib, and pyshp; pikepdf; LuaLaTeX (built with TeX Live 2023; on Ubuntu it needs `texlive-luatex`) with tagpdf, fontspec, tcolorbox, enumitem, booktabs, xurl; DejaVu fonts; Node.js; Chrome or Chromium for the browser check. The finished site needs none of these.

## Model figures

Each problem has one model figure drawn from its equations by `source/make_figures.py`: 27 vector SVGs for the site in `dist/assets/figures/` and matching 220 dpi PNGs for the PDFs in `source/figures_png/`. The script fixes the palette and typography at the top (12 pt body, 12.5 pt axis labels, 13 pt titles, 11.5 pt ticks and legends) and keeps every figure at most 7.5 in wide in its tight bounding box so its type stays large inside the 720 × 500 px `.model-figure` box; `save()` raises any remaining label below 11 pt, exports with consistent padding, and omits timestamps so rebuilds are reproducible. `tests/check_figures.py` renders every figure in memory with Matplotlib's Agg backend and fails if any visible label is below the floor, would render smaller than 13.5 CSS px, collides with another text box, or if an annotation or legend covers plotted data; the tight figure may be at most 7.6 × 5.0 in. To change a figure, edit its function, rerun `python3 source/make_figures.py`, rebuild the PDFs with `python3 source/build_pdfs.py`, and run the checks (or run `python3 source/build_all.py`).

## Photographs and credits

Each problem card carries one photograph of its place or subject above the problem text, with a caption giving the photographer or agency, the license, and a link to the Wikimedia Commons file page. All photographs are public domain or under CC0, CC BY, or CC BY-SA; they keep their own licenses and are not covered by the MIT License of this site. The 27 images live in `dist/assets/photos/<problem-id>.jpg` (resized to at most 1000 px on the long side), and each problem's `photo` entry in `source/content/week_*.py` holds the file name, alt text, credit, license, license URL, and Commons page. The same credits are listed on the [Data & sources](dist/sources.html) page under “Image credits”. To replace a photograph, update that `photo` entry, drop the new JPEG into `dist/assets/photos/` under the same file name, and run `python3 source/build.py` and the validators.

## Not included (compared with the Math 23B site)

YouTube video cards, picture hints, and whiteboard-kit images were not made for this version. The playbook explains how to make them.
