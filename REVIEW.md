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
- `tests/validate_site.py`: pages, links, anchors, assets, PDFs, CSVs, the MathJax bundle, context length, model panels, figures, a storage key distinct from the Math 23B site, and GitHub project-subpath compatibility.
- `tests/browser_check.py`: every page rendered in headless Chrome at phone width with every hint revealed: no MathJax errors and no sideways scrolling.
- Every figure was looked at and relabeled where text overlapped.
- Prose was checked against the computed values; unsourced descriptive claims found in review were removed or replaced with sourced ones.

## Revision log: three exposition passes (December 7, 2026)
1. **Problem prose.** Every context, prompt, hint, solution, and discussion was re-read against the computed values. Corrected reasoning:
   - Nile Delta discussion: a coastal bulge *lowers* the share of the delta within 20 km of the sea (to about 20% for a 20 km parabolic bulge), because land added at the coast moves the coastal band rather than thickening it. The earlier answer said the share rises. The reflection now names the bulge, and the reality check no longer claims the real share is higher.
   - Foucault pendulum: the reality check compared the 1.1% gap with the period's 0.6% alone; it now uses the 1.35% bound from (c). The discussion called timing the better single target, but its own numbers favor the length.
   - Taranaki: the track's average incline used arctan of a distance measured along the ground; it now uses arcsin (about 26.5°).
   - Sharper reasons in several solutions: the exact Taylor argument for the least-squares global minimum, the fixed-shape girth argument for the parcel and tube, a Coriolis check on Typhoon Tip's cyclostrophic estimate, integration by parts written out for the atmosphere, and curvature's 16 m effect on the half-mass height.
   - The last solution step is now labeled "Reality check" (formerly "Reconciliation").
2. **Week level.** Each week page and worksheet PDF opens with "The idea this week", a 140–175 word overview of the central idea and how the three problems use it. "Formulas" became "Key facts", with hypotheses stated (continuity for Clairaut and the second derivative test, differentiability, Lagrange candidates with the gradient of the constraint nonzero, Fubini, change of variables).
3. **Fresh eyes.** Removed a giveaway: the Week 3 overview stated the answer to the NDVI limit question, which is multiple choice. Split sentences over about 38 words, replaced vague words ("simply", "easy"), and adopted American spelling throughout to match the Math 23B site (meter, liter, amphitheater), keeping quoted source values and proper names as published.

Every number added in these passes is re-derived in `source/validate_math.py` (`prose_checks`).

## Revision log: linear steps (December 22, 2026)
4. **One line of reasoning.** The designer found that a paper checklist beside separate answer boxes made the problems non-linear. All 27 problems are now written in steps, following `source/WRITING_GUIDE.md`: a short paragraph, then boxes that check that same work, then the step worked out. There are 169 checks (81 before). The former checklists, discussion questions, and reality checks became checked steps, or were cut where they only repeated something.
   - `validate_math.py` derives all 169 answers again from the published values and re-derives the numbers in the prose.
   - Figures were redrawn where labels touched lines, and captions now match the step after which they appear.
   - The first format, the unused visual math editor (MathLive), and the unused code for videos and picture hints were removed.
5. **Accessibility.** The site was rebuilt to WCAG 2.1 AA. What was wrong before: formulas had no text for screen readers, answer boxes had no names that said which entry they were, several colors and most figure labels had too little contrast, some figures used color alone, and pages scrolled sideways at 320 px. `tests/browser_check.py` now tests all of this on every page.
   - The PDFs are now built with LuaLaTeX and tagged, with every formula in words. `tests/check_pdfs.py` reads all 18 by their tags, in the order of the website.
   - veraPDF 1.30.4 accepts all 18 PDFs as PDF/UA-1. Its first run found two font problems, now fixed: an optional font table that LuaTeX fills wrongly, and large brackets, roots, and integral signs without Unicode characters.
   - Still open: a test by someone who uses a screen reader, on the pages and on the PDFs.

## Open items for the designer
- Titles, subtitles, region labels, and the choice of settings are first drafts for your approval.
- YouTube video cards, picture hints, and whiteboard kits are not included yet.
- Some models rest on labeled assumptions that you may want to change: the California Aqueduct’s 2:1 side slopes (the source gives only width and depth), the symmetric Mauna Kea–Mauna Loa surface and its 20 km unit, the bowl width of Typhoon Tip, and the lodge’s position on Taranaki.
- Published values that disagree between sources are noted on their cards (Fuji trailheads, Chimborazo’s height, the Colosseum arena, FAST’s panel count, CO₂’s critical temperature in the Max Planck article).

## Limits
- The answer checker samples formulas numerically; it does not grade reasoning, sketches, or units on paper.
- Models are teaching simplifications; each problem compares its model with published values.
