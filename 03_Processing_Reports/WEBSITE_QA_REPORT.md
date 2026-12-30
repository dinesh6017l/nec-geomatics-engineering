# Website quality-assurance report

Generated: 2026-12-30

## Data integrity

- Runtime dataset: 4,474 unique question IDs; 10 chapters; 60 subtopics; 3 independent full mocks.
- App startup validation checks unique IDs, all mock references, valid four-option answer keys, ten configured questions per chapter, and coverage of all subtopics.
- Unclassified and invalid-answer records remain searchable with review status; they are excluded from full mock tests.
- Full mock answers and explanations are hidden during an active attempt and revealed only after submission.

## Checks performed

- `npm run typecheck` — passed.
- `npm run build` — passed with Vite 6.4.6.
- `npm run test:smoke` with installed Chrome — passed. It exercised data loading, chapter overview, mock launch, the 100-question navigator, answer and review-marker persistence across refresh, a known-answer score reconciliation (1 correct / 0 incorrect / 99 unanswered), submission, question search, bookmarks, practice-answer persistence, timed auto-submit, and corrupted-LocalStorage recovery.
- Responsive viewport smoke checks — 1365 px desktop, 768 px tablet, and 390 px mobile; no horizontal overflow at tablet/mobile widths; mobile navigation opened and routed to syllabus.
- `npm audit` — 0 vulnerabilities.
- Workbook pipeline QA — 22 passed, 0 failed (see `quality-assurance.json`).

## Scope and limitations

The site has no backend, account, remote tracking, or external AI dependency. Study progress is stored in browser LocalStorage. The 120-minute timer is a provisional setting; the 10-per-chapter allocation is reported revised guidance, not independently verified from a newer official NEC notice. Check the current NEC session notice.
