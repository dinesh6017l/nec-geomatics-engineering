# NEC Geomatics Engineering Examination Preparation

An independent, local-first React/TypeScript study platform built from the processed question bank and the supplied syllabus PDF. It is not operated by or affiliated with the Nepal Engineering Council.

## Install and run

Requirements: Node.js 20+ and npm.

```bash
cd 04_Website
npm install
npm run dev
```

Open the local URL printed by Vite. No backend, account, external AI API, or third-party data service is required.

## Checks and production build

```bash
npm run typecheck
npm run build
npm run preview
npm run test:smoke
```

The browser smoke test uses Playwright with an installed Chrome or Edge. It checks data loading, mock launch, the 100-item navigator, answer and review-marker persistence, known-answer scoring, submission, question search, bookmarks, practice persistence, mobile navigation, and time-expiry auto-submit.

The smoke test also checks horizontal overflow on the main study pages at 360, 390, 430, 768, 1024, 1366, and 1440 pixels, formula data loading/rendering and chapter/topic filters. The interface uses a compact navigation menu below the tablet breakpoint and a touch-first, single-question exam layout on phones. The question palette opens on demand; exam answers remain hidden until submission and review.

`npm run build` invokes Vite with its runner config loader for reliable builds in restricted Windows environments.

## Data layout

Validated local data lives in `public/data/`:

- `questions.json` — stable IDs, question text/options, source labels, answer/explanation fields, syllabus mapping, difficulty/type, and review flags. It includes unclassified records; mock tests only reference valid mapped questions.
- `syllabus.json` — the 10 extracted official chapters and 60 coded subtopics.
- `mock-tests.json` — question IDs and audited distribution for each full mock.
- `exam-config.json` — marks, question count, duration setting, and pattern caveat. The 120-minute duration is explicitly provisional.
- `revision.json` — compact revision notes derived from the workbook.
- `dataset-meta.json` — counts and data provenance.

The app validates unique IDs, all mock references, valid mock answer keys, ten questions per chapter, and coverage of all 60 subtopics before rendering.

## Updating questions and syllabus data

1. Review the sources and run the self-contained Python pipeline (it contains copies of both original inputs):

   ```powershell
   cd ..\05_Documentation\processing_pipeline
   python -m pip install -r requirements.txt
   python run_all.py
   python scripts\export_website_data.py
   ```

2. The exporter writes the rebuilt structured data to `04_Website/public/data/`. Return to `04_Website` and run `npm run typecheck`, `npm run test:smoke`, and `npm run build` again.

Question IDs are stable source-row IDs (`SRC…`) or official-code-based generated IDs (`GEN-…`). Preserve these IDs when editing a question; if adding a new item, assign a unique ID and ensure every mock reference resolves. Do not silently change a source answer key. New items must remain labeled as syllabus-derived.

## Examination configuration

`public/data/exam-config.json` is the runtime configuration. It contains the 100-question, 100-mark working model, one mark per question, the configured time limit, chapter distribution, and a provisional-pattern note. `mock-tests.json` supplies each independent paper’s exact question order. The UI does not hardcode a question set.

The official NEC model PDFs found in the project verify a 100 × 1 mark format. The 10-per-chapter allocation is documented as reported revised guidance, not independently confirmed in a newer official NEC notice. Check the current NEC session notice before relying on timing or distribution assumptions.

## Local progress and privacy

Attempts, answers, remaining-time deadlines, review marks, practice answers, bookmarks, difficult markers, and revision checks are stored in browser LocalStorage under `nec-geomatics-user-state-v1`. There is no login and no remote tracking. Refreshing an active exam restores its saved answers and uses the stored deadline. Clearing browser data clears local progress. The Progress page also provides an explicit clear action.

If saved JSON is malformed or from an unsupported version, the app opens with an empty profile and displays a storage warning rather than crashing.

## Technical learning library

Learning routes: `/learn` (global local search), `/knowledge` (10 chapters / 60 syllabus subtopics), `/formulas`. Search indexes local syllabus, question and revision data with exact/token matching, curated aliases and abbreviation expansion, and edit-distance typo tolerance. Search is lexical and rule based; it does not use embedding-based semantic retrieval or a remote API. `/` focuses the search field when the learning search page is open.

Formula records are stored in `public/data/formulas.json` and validated against stable IDs and official chapter/subtopic relationships at load time. KaTeX renders all indexed expressions. Formula search supports chapter, topic, symbols/keywords and title; records include units, assumptions, worked examples, cautions and source links. Formula records are an initial curated set, not an exhaustive inventory: 55 records map to 38 of 60 syllabus subtopics, with 22 subtopics still marked for applicability/completeness review. See `../03_Processing_Reports/FORMULA_COVERAGE_AUDIT.md`.

## Mathematical and explanation display

The website uses the locally installed KaTeX package for authored display equations and delimited inline mathematics. The parallax question `SRC01700` has an independently recalculated answer and a single aligned calculation. Inherited formula text not yet verified is listed in the workbook `Formula_Review_Queue` and omitted from student explanations. See `CONTENT_PRESENTATION_AUDIT.md` for verification scope and the NPTEL reference used for the stereo-parallax relationship.

The glossary page and its local term collection have been removed. Search now indexes syllabus topics, questions, revision notes and formulas.

## Completed mock-test answer review

The result page reloads completed attempts from local browser storage and resolves every mock question by its stable ID against `public/data/questions.json`. It shows the full question, each source option, the saved response, the source answer key, and the existing explanation. Correct options receive a pale green indicator; an incorrect selected option receives a pale red indicator. The review filters cover all, incorrect, unanswered, correct, and marked questions. Review presentation does not change scoring or saved responses.

## Interface style

The interface uses a restrained academic layout with neutral surfaces, clear typography, thin separators, and responsive spacing. The mock answer review keeps that minimal presentation while using muted green and red only to distinguish answer states.
