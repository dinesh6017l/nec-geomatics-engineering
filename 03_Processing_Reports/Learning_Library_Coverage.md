# Learning library coverage and QA

Generated for the local React study site. Content is drawn from the supplied extracted syllabus, current question bank, and revision JSON. Search is local weighted lexical retrieval with curated aliases, abbreviation expansions, token matching, and edit-distance-one tolerance for tokens longer than three characters. It does not use embeddings or claim AI semantic retrieval.

## Coverage

- 10/10 official chapters and 60/60 syllabus subtopics indexed from `syllabus.json`.
- Search also indexes the question bank and revision notes.
- 10 hand-authored formula entries, 22 glossary entries, and 5 original inline SVG schematics.
- All figures are labeled schematics, not scale-accurate instrument drawings. The SVGs are authored inline and scale responsively with accessible labels.
- Formula display currently uses readable Unicode/plain mathematical notation with a horizontally scrollable equation panel and screen-reader label. KaTeX was not added: npm installation failed because the local npm cache returned EPERM. The implementation does not claim LaTeX or KaTeX rendering.

## QA limits

The library is a useful connected starting point, not a complete expert-authored lesson for every subtopic. Formula examples are limited to the listed entries. Search matches question text, official topic titles/descriptions, formulas and revision notes; semantic relatedness is only represented by explicit curated aliases. Validate formula applicability, sign conventions and source edition against the governing course references before high-stakes use.

The existing Playwright smoke flow passes, including no-horizontal-overflow checks for main routes at 360, 390, 430, 768, 1024, 1366 and 1440 px. The production build and TypeScript check pass.


## Current interface note (2026-12-30)

The earlier initial-library counts above are historical. The technical glossary route, content, navigation entry and glossary search indexing were removed at the user?s request. The generated figure route was also removed under the no-figures direction.
