# Processing report

Generated: 2026-12-30

- Input workbook records scanned and archived: **4,414**.
- Single-cell CSV-like rows recovered: **89**.
- Original question wording/options/answer-key corrections: **0**; no technical content was silently altered.
- Rows with structurally invalid MCQ option count or answer index: **21** (retained; not silently discarded).
- Original sources: NEC: 100, NEC-PartThree: 89, NEC-SECOND: 1,072, Nec Third: 3,153.
- Rule-classified collected questions: **1,733 / 4,414**; **2,681** remain for review.
- Curated syllabus-derived questions: **60**, clearly labeled; no AI model/API was used.
- Exact duplicate groups / near-duplicate pairs flagged: **211 / 2348**; no archive records removed.
- Recognized numerical patterns independently recomputed: **88**; mismatches flagged: **0**. Other source answer keys were preserved but not exhaustively recalculated.
- Full mock tests: **3**, each verified at 100 questions, 10 per chapter and at least one per official subtopic; no question ID repeats across mock tests.
- Pattern evidence/caveat: Applied as the reported revised NEC structure. Official NEC 2025 model-question PDFs confirm 100×1 format; the 10-per-chapter allocation is documented by contemporaneous exam guidance, while no newer official notice located in this check changed it. Candidates should recheck the session-specific notice.
- Practice sets: 10 chapter, 60 subtopic, 9 numerical and 11 weak-area sets.
- Quality assurance: **22 passed, 0 failed**.

## Important limits

Classification is deterministic keyword-based triage, not expert/AI semantic validation. Questions without a sufficiently clear rule match are left unclassified. Original answer keys and wording are preserved; only recognized numerical families were recalculated. Generated questions are syllabus-derived practice material, not previous-year questions, and should receive subject-expert review before high-stakes use.

## Chapter-wise mapped question distribution

| Chapter | Chapter title | Collected | Generated | Total |
|---:|---|---:|---:|---:|
| 1 | Fundamentals of Surveying | 281 | 6 | 287 |
| 2 | Photogrammetry, Remote Sensing and Image Processing | 184 | 6 | 190 |
| 3 | Geodesy and Gravity Field | 174 | 6 | 180 |
| 4 | Cadaster, Land use, and Land Management | 236 | 6 | 242 |
| 5 | Global Navigation Satellite System (GNSS) | 199 | 6 | 205 |
| 6 | Cartography and Geo-Visualization | 87 | 6 | 93 |
| 7 | Spatial Data Management System and Spatial Data Infrastructure | 139 | 6 | 145 |
| 8 | Geographic Information System | 121 | 6 | 127 |
| 9 | Engineering Survey | 64 | 6 | 70 |
| 10 | Project Planning, Design and Implementation | 248 | 6 | 254 |
## Mock set expansion (2026-12-30)

The project now contains **50 structurally validated full mock sets** (100 items each; 10 per chapter; each of the 60 official subtopics covered). Question reuse across sets is allowed and tracked; no set repeats an ID. The eligible pool had 1,670 mapped, structurally answerable, non-exact-duplicate records, and 1,479 were used across the set collection.

This is not a claim that all answer keys or explanations are expert verified. The inherited audit independently recalculated 88 recognized numerical question patterns with zero mismatches; most source answer keys were preserved but not independently checked. AI-generated / syllabus-derived questions remain explicitly labeled. Review `Set_Quality_Report.json` and `Question_Reuse_Statistics.json` for details.

## Audit clarification (2026-12-30)

A later project audit found that `01_Original_Files/NEC_Geomatics_MCQ_Syllabus.pdf` is a 110-page collection of 864 practice questions, not the official syllabus PDF. The official syllabus source is `01_Original_Files/geomatics_engineering_licenses.pdf`. The 864-question review file is now separately recorded in `Additional_1000_Review`; its keys remain unverified and none were promoted. The workbook’s 50 existing sets contain 1,479 unique question IDs across 5,000 slots, so they are reusable practice sets rather than 50 independent unique sets. See `PROJECT_AUDIT_REPORT.md`, `ADDITIONAL_REVIEW_IMPORT_REPORT.md` and `MOCK_TEST_UNIQUENESS_REPORT.md` for audited scope and limits.

## Formula library update (2026-12-30)

A structured formula catalog and workbook sheets (`Formula_Library`, `Formula_Coverage_Audit`) were added. The website loads and validates these records and renders their equations with KaTeX. The current inventory has 55 entries mapped to 38 of 60 syllabus subtopics. This is a seed inventory: the 22 unmapped subtopics remain for formula applicability/completeness review, and the formulas are not labelled fully expert-verified. The figure route and generated SVG diagrams were removed to match the current no-figures requirement.
