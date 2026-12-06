# Review of Around the World in Several Variables

Designed by [Abhinav Jha](https://abhinav_jha.codeberg.page/). Status of the first version (December 2026), built from the Math 23B playbook.

## Content
- 27 problems (9 weeks × 3 core problems), 81 checked parts, two hints per part, a whiteboard checklist, a full solution, and a discussion answer per problem.
- 50 cited sources (see `DATA_SOURCES.md`), every one opened and read on 2026-12-06; secondary sources (encyclopedias, a curated database, a teaching table) are labeled as such in their notes.
- 27 model figures drawn from the model equations, and a home-page map of the 18 problems with a location.
- Weekly skills follow the UCSC catalog description of Math 22 and recent public syllabi (Stewart chapters 12–15; *Active Calculus Multivariable*); `SKILL_COVERAGE.md` shows where each skill is practiced.

## Verification
- `source/validate_math.py`: every checked answer re-derived independently in SymPy from the model, plus sanity checks against published values (wind chill chart, CO₂ critical point, census total, NOAA’s Chimborazo statement, surface pressure, and others).
- `tests/checker.test.cjs`: every expected answer accepted, a wrong answer rejected, rounded answers accepted at each part’s precision, coarser answers rejected, LaTeX and Unicode input.
- `source/build_pdfs.py`: all 18 PDFs compile with no errors, overfull boxes, or missing glyphs.
- `tests/validate_site.py`: pages, links, anchors, assets, PDFs, CSVs, MathJax and MathLive bundles, context length, model panels, figures, a storage key distinct from the Math 23B site, and GitHub project-subpath compatibility.
- `tests/browser_math_check.py`: every page rendered in headless Chrome at phone width with every hint revealed: no MathJax errors and no sideways scrolling.
- Every figure was looked at and relabeled where text overlapped.
- Prose was checked against the computed values; unsourced descriptive claims found in review were removed or replaced with sourced ones.

## Open items for the designer
- Titles, subtitles, region labels, and the choice of settings are first drafts for your approval.
- Photographs, YouTube video cards, picture hints, and whiteboard kits are not included yet.
- Some models rest on labeled assumptions that you may want to change: the California Aqueduct’s 2:1 side slopes (the source gives only width and depth), the symmetric Mauna Kea–Mauna Loa surface and its 20 km unit, the bowl width of Typhoon Tip, and the lodge’s position on Taranaki.
- Published values that disagree between sources are noted on their cards (Fuji trailheads, Chimborazo’s height, the Colosseum arena, FAST’s panel count, CO₂’s critical temperature in the Max Planck article).

## Limits
- The answer checker samples formulas numerically; it does not grade reasoning, sketches, or units on paper.
- Models are teaching simplifications; every solution ends by comparing the model with published values.
