# NEC Geomatics Engineering Project

Independent question-bank and examination-preparation system built from the two supplied local source files. This is not an official NEC website.

## Project contents

- `01_Original_Files/` — untouched copies of the supplied Excel bank and syllabus PDF. The supplied PDF in this workspace was named `geomatics_engineering_licenses.pdf`.
- `02_Processed_Workbook/` — editable 16-sheet master workbook and structured intermediate JSON.
- `03_Processing_Reports/` — processing/coverage reports, distribution-audit JSON and CSV, correction log, duplicate review, and QA output.
- `04_Website/` — responsive React + TypeScript examination preparation site using the processed JSON.
- `05_Documentation/` — question-bank and website documentation, plus modular processing scripts.

## Start the website

Requires Node.js 20+ and npm.

```powershell
cd 04_Website
npm install
npm run dev
```

Run checks and production build:

```powershell
npm run typecheck
npm run test:smoke
npm run build
npm run preview
```

The smoke test requires an installed Chrome or Edge and uses Playwright. It verifies the exam flow and local persistence in a real browser.

## Workbook and data

Open `02_Processed_Workbook/NEC_Geomatics_Engineering_Complete_Question_Bank.xlsx`. The workbook contains the source archive, official syllabus, classified bank, mock papers, answer/explanation sheets, duplicate and correction review, and a per-test distribution audit. The website’s data source is `04_Website/public/data/`.

## Validation and limitations

The final workbook passed 22 automated QA checks. All 4,414 source rows are retained; 89 CSV-like rows were recovered. There are 60 explicitly labeled syllabus-derived items and three independent 100-question mocks. The full mock audit verifies ten questions per chapter, all 60 subtopics, valid mapped items, and no repeated question IDs across mocks.

Classification is deterministic keyword triage. **2,681 source records remain in Unclassified Review**, not forced into unrelated topics. Twenty-one structurally invalid MCQs are flagged. Eighty-eight recognized numerical patterns were independently recalculated with no mismatches; the rest of the original answer keys were preserved but not exhaustively independently verified. Refer to `03_Processing_Reports/PROCESSING_REPORT.md` and `SYLLABUS_COVERAGE_REPORT.md` for details.

The official NEC model-question examples found verify 100 × 1 mark. The chapter allocation is treated as reported revised guidance because no newer official NEC notice restating it was located. The configured 120-minute website timer is provisional. Always check the current session’s NEC notice.

## Expanded mock examinations

`02_Processed_Workbook/NEC_Geomatics_Engineering_Complete_Question_Bank.xlsx` now includes 50 full mock sets, answer keys, explanations, per-set distribution checks, reuse statistics, generated-question register, and unverified-question register. A pre-expansion workbook backup is retained beside it. Website data is in `04_Website/public/data/mock-tests.json` and `mock-set-details.json` (the existing question-ID-based interface remains supported).

Rebuild the expansion with `python 05_Documentation/processing_pipeline/scripts/expand_mock_sets.py`. It reads the processed question bank and set configuration declared at the top of the script. The reported 120-minute duration remains provisional. Source answer keys were not exhaustively verified, so treat these as practice sets pending expert review.

## Audit status (2026-12-30)

The 864-question review compilation and actual official syllabus were distinguished during audit. The review compilation is available in a separate, unverified workbook sheet; no source answers were promoted without independent verification. Existing 50 practice sets reuse question IDs. See `03_Processing_Reports/PROJECT_AUDIT_REPORT.md` for full findings and the current completion boundary.

## Latest verification

On 2026-12-30, `npm.cmd run test:smoke` and `npm.cmd run build` passed in `04_Website`. The smoke run covered its listed workflows; it is not a claim that every route was manually inspected at every viewport. See `03_Processing_Reports/WEBSITE_TEST_REPORT.md`.

## Formula library update (2026-12-30)

The formula catalog is now structured in `02_Processed_Workbook/data/formulas.json` and mirrored to `04_Website/public/data/formulas.json`. It has 55 records with stable IDs, LaTeX, variables/units, assumptions, worked examples, cautions and references. The Formula Library uses KaTeX, topic/chapter filters and a LaTeX copy control. The coverage audit maps records to 38 of 60 syllabus subtopics and lists 22 without an indexed formula; this is not a completeness claim. See `03_Processing_Reports/FORMULA_COVERAGE_AUDIT.md`.

The current learning interface follows the no-figure requirement: figure routes and SVG illustrations were removed. Concept explanations use text and equations.
