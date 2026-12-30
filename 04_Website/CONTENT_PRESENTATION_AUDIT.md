# Content Presentation Audit

Date: 2026-12-30

## Corrections made

- Installed KaTeX locally and added accessible rendering for display and inline expressions. The formula library now renders 10 authored equations through KaTeX; raw source formulas are not blindly rendered.
- Corrected question `SRC01700`. Its preserved answer index is D. Independent recalculation: `(1500 − 200) × 1.5 / (90.0 + 1.5) = 1950 / 91.5 = 21.311… m`, rounded to **21.3 m**. The answer key remains Option D.
- Added the technical explanation, a single aligned calculation, symbol/unit definitions, assumptions, direction-of-height interpretation, useful exam distinction, and a responsive original SVG stereo-ray schematic. No external figure was copied. The figure caption links to NPTEL's *Module 3: Photogrammetry, Lecture 20: Stereoscopy and parallax*, which documents vertical stereo geometry and states equal flying height and truly vertical photography as assumptions for the parallax relation: https://archive.nptel.ac.in/content/storage2/courses/105104100/lectureC_32/C_32_4.htm
- Consolidated study and result review into Correct answer, one Explanation, optional Calculation / Formula, optional Figure, and optional Exam tip. Removed duplicate “Correct answer” option badges and hid irrelevant formula/memory/distractor rows.
- Added KaTeX-aware inline math handling for question stems, options, and explanation text when source data uses standard `$…$`, `$$…$$`, `\\(…\\)`, or `\\[…\\]` delimiters.
- Preserved the question ID, original source fields and answer choice. Added an answer-verification entry to the workbook correction log.

## Formula verification and review status

- **Verified in this correction:** the aerial-photo parallax computation in `SRC01700`; the stated relationship and assumptions were checked against the NPTEL photogrammetry lecture above.
- 10 existing formula-library items render with KaTeX. They are presented with variable descriptions and use cautions; this pass did not independently verify every one against a cited edition.
- **651 inherited question formula fields remain in `Formula_Review_Queue`** and are hidden from students until independently checked. Many source values were generic text or mixed working, so converting all to equations without review would risk teaching errors.
- Existing source answer keys and explanations outside the corrected record have not received a full subject-matter audit in this pass. Records with no meaningful explanation remain without one rather than showing filler.

## Figure assets and attribution

- The `SRC01700` stereo-ray diagram is an original SVG authored for this site and labeled “not to scale”. Its concept and assumptions are linked to the NPTEL resource above. There are no external raster assets to download or license.
- The five library figures are locally authored SVG schematics with concept-reference captions to USGS, NOAA NGS, GPS.gov and NPTEL material. No source image is reproduced; each is labeled not to scale.

## Validation

- TypeScript check: passed.
- Production build: passed.
- Playwright smoke flow: passed, including formula rendering and the `SRC01700` answer / calculation / attribution check, plus the home route at 360, 390, 430, 768, 1024, 1366 and 1440 px; all main routes at 390 px; and new learning routes at 390, 768 and 1440 px.

