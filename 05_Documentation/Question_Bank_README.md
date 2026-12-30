# NEC Geomatics Engineering Question Bank

## Deliverables

- `NEC_Geomatics_Engineering_Complete_Question_Bank.xlsx` — master editable Excel workbook.
- `PROCESSING_REPORT.md` — recovery, mapping, duplicate, validation and output counts.
- `SYLLABUS_COVERAGE_REPORT.md` — all 60 official subtopics and collected/generated coverage.
- `data/` — structured intermediate datasets and audit JSON.
- `scripts/` — modular Python pipeline.

## Workbook guide

- `Dashboard`: counts, chapter distribution and links.
- `Official_Syllabus`: extracted official 10-chapter / 60-subtopic taxonomy and coverage.
- `NEC_Sample`: first 100 source questions.
- `Chapter_Wise_Bank`, `Practice_Sets`, `Full_Mock_Tests`: categorized bank and set papers.
- `Answer_Key`, `Detailed_Explanations`, `Numerical_Practice`: answer support and calculation review.
- `Quick_Revision_CheatSheet`: compact definitions/formulas/memory cues.
- `Set_Distribution_Audit`: test-by-test chapter/subtopic/source/difficulty/numerical checks.
- `Question_Statistics`, `Duplicate_Review`, `Correction_Log`, `Unclassified_Review`, `Original_Data_Archive`: review and traceability.

## Pattern and distribution basis

Applied as the reported revised NEC structure. Official NEC 2025 model-question PDFs confirm 100×1 format; the 10-per-chapter allocation is documented by contemporaneous exam guidance, while no newer official notice located in this check changed it. Candidates should recheck the session-specific notice.

NEC official guideline: https://nec.gov.np/page/general-registration-exam-guidelines
Official NEC model example (100 × 1): https://nec.gov.np/uploads/Model%20Question%20Registration/1763714760394_Model%20question%20of%20Civil%20Engineerin.pdf
Official NEC notices: https://www.nec.gov.np/notices
Reported revised chapter-allocation reference: https://edusanjal.com/exam/nepal-engineering-council-registration-examination/

The full mock allocation gives every subtopic one base question. Four additional slots per chapter are weighted by official excerpt breadth, technical depth, computational importance, representation in the first 100 NEC sample questions, and inverse source-bank coverage. The weights and per-test subtopic counts are recorded in `data/sets.json` and the audit sheet. Three independent 100-item mocks were generated; no question ID repeats across them.

## Re-running / configuration

Install `openpyxl` and `pypdf`, then run `python run_all.py`. `config.json` controls numerical-practice chunk size, full mock count, seed, and distribution weights; chapter-wise and subtopic-wise practice sets retain all mapped material and therefore vary in length. The original source workbook and PDF are read-only inputs; scripts write all derived data and outputs separately.

## Review cautions

Rule-based classification left 2,681 collected questions unclassified for expert review. All source records remain in `Original_Data_Archive`. Original answer keys are never silently changed. The 21 structurally invalid MCQs are flagged. Only 88 recognized numerical patterns were recalculated; do not treat all collected answer keys as independently verified. Generated questions are clearly labeled syllabus-derived and are not represented as historical NEC questions.