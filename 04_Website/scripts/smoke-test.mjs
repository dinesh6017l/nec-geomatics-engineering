import { spawn } from 'node:child_process';
import path from 'node:path';
import process from 'node:process';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const viteBin = path.join(root, 'node_modules', 'vite', 'bin', 'vite.js');
const chromePaths = process.platform === 'win32'
  ? ['C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe','C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe','C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe']
  : process.platform === 'darwin'
    ? ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']
    : ['/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser','/usr/bin/microsoft-edge'];
const chromePath = chromePaths.find((candidate) => existsSync(candidate));
if (!chromePath) throw new Error('No installed Chrome/Edge executable was found for the smoke test.');

const server = spawn(process.execPath, [viteBin, 'preview', '--configLoader', 'runner', '--host', '127.0.0.1', '--port', '4179', '--strictPort'], { cwd: root, stdio: 'ignore' });
let browser;
const errors = [];
const questionData = JSON.parse(readFileSync(path.join(root, 'public', 'data', 'questions.json'), 'utf8'));
const formulaData = JSON.parse(readFileSync(path.join(root, 'public', 'data', 'formulas.json'), 'utf8'));
assert.equal(new Set(formulaData.formulas.map((formula) => formula.id)).size, formulaData.formulas.length, 'formula IDs should be unique');
async function assertOptionReadability(locator, label) {
  const style = await locator.first().evaluate((element) => {
    const computed = getComputedStyle(element);
    return { fontSize: parseFloat(computed.fontSize), fontWeight: parseInt(computed.fontWeight, 10), paddingTop: parseFloat(computed.paddingTop), paddingBottom: parseFloat(computed.paddingBottom) };
  });
  assert.ok(style.fontSize >= 16, `${label} text should be at least 16px (got ${style.fontSize}px)`);
  assert.ok(style.fontWeight >= 400 && style.fontWeight <= 500, `${label} text weight should be 400–500 (got ${style.fontWeight})`);
  assert.ok(style.paddingTop >= 14 && style.paddingBottom >= 14, `${label} vertical padding should be at least 14px`);
}
async function waitForServer() {
  for (let i = 0; i < 50; i += 1) {
    try { const response = await fetch('http://127.0.0.1:4179/'); if (response.ok) return; } catch { /* wait for Vite */ }
    await new Promise((resolve) => setTimeout(resolve, 300));
  }
  throw new Error('Vite development server did not start.');
}
try {
  await waitForServer();
  browser = await chromium.launch({ executablePath: chromePath, headless: true, args: ['--disable-gpu'] });
  const context = await browser.newContext({ viewport: { width: 1365, height: 900 } });
  await context.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: 'http://127.0.0.1:4179' });
  const page = await context.newPage();
  page.on('pageerror', (error) => errors.push(`pageerror: ${error.message}`));
  page.on('console', (message) => { if (message.type() === 'error') errors.push(`console: ${message.text()}`); });

  await page.goto('http://127.0.0.1:4179/');
  await page.getByRole('heading', { name: /Geomatics/ }).first().waitFor();
  await page.locator('.overview-strip').waitFor();
  assert.equal(await page.locator('.chapter-index li').count(), 10, 'homepage should show 10 official chapters');

  await page.getByRole('link', { name: 'Mock tests' }).click();
  await page.getByRole('heading', { name: 'Mock examinations' }).waitFor();
  assert.equal(await page.locator('.mock-row').count(), 50, 'all 50 mock papers should load');
  await page.locator('.mock-action').first().click();
  await page.getByRole('heading', { name: 'Question navigator' }).waitFor();
  assert.equal(await page.locator('.navigator-number').count(), 100, 'exam navigator should contain 100 questions');
  const firstExamId = await page.locator('.exam-progress-line .mono-tag').innerText();
  const firstExamQuestion = questionData.find((question) => question.id === firstExamId);
  assert.ok(firstExamQuestion && firstExamQuestion.correctIndex !== null, 'mock question should have a validated key');
  await assertOptionReadability(page.locator('.exam-option'), 'desktop exam options');
  await page.setViewportSize({ width: 390, height: 844 });
  await assertOptionReadability(page.locator('.exam-option'), 'mobile exam options');
  await page.setViewportSize({ width: 1365, height: 900 });
  await page.locator('.exam-option').nth(firstExamQuestion.correctIndex).click();
  assert.match(await page.locator('.exam-meta-bar').innerText(), /1 answered/);
  await page.getByRole('button', { name: /Mark for review/ }).click();
  await page.getByRole('button', { name: 'Next' }).click();
  const secondExamId = await page.locator('.exam-progress-line .mono-tag').innerText();
  const secondExamQuestion = questionData.find((question) => question.id === secondExamId);
  assert.ok(secondExamQuestion && secondExamQuestion.correctIndex !== null, 'second mock question should have a validated key');
  const wrongOptionIndex = (secondExamQuestion.correctIndex + 1) % secondExamQuestion.options.length;
  await page.locator('.exam-option').nth(wrongOptionIndex).click();
  await page.reload();
  await page.getByRole('heading', { name: 'Question navigator' }).waitFor();
  assert.equal(await page.locator('.navigator-number.answered').count(), 2, 'exam responses should survive refresh');
  assert.equal(await page.locator('.navigator-number.review').count(), 1, 'review marker should survive refresh');
  page.once('dialog', (dialog) => dialog.accept());
  await page.getByRole('button', { name: 'Submit examination' }).first().click();
  await page.getByRole('heading', { name: 'Examination result' }).waitFor();
  await page.reload();
  await page.getByRole('heading', { name: 'Examination result' }).waitFor();
  assert.equal(await page.locator('.result-question').count(), 100, 'submitted test should review all questions');
  assert.equal(await page.locator('.result-score-line strong').innerText(), '1', 'one known-correct answer should score exactly one mark');
  const resultCounts = await page.locator('.result-counts strong').allInnerTexts();
  assert.deepEqual(resultCounts, ['1', '1', '98'], 'correct, incorrect, and unanswered totals should reconcile');

  assert.equal(await page.locator('.result-review-option').count(), 400, 'review should display all four source options for every mock question');
  assert.equal(await page.locator('.result-question').nth(0).locator('.result-review-option.review-option-correct').count(), 1, 'correct response should highlight the source answer');
  assert.equal(await page.locator('.result-question').nth(1).locator('.review-option-selected-wrong').count(), 1, 'incorrect response should highlight the selected source option');
  assert.equal(await page.locator('.result-question').nth(1).locator('.review-option-correct').count(), 1, 'incorrect response should also highlight the correct source option');
  assert.match(await page.locator('.result-question').nth(2).innerText(), /Not Answered/);
  assert.equal(await page.locator('.result-question').nth(2).locator('.review-option-correct').count(), 1, 'unanswered question should highlight the correct source option');
  await page.getByRole('button', { name: 'Incorrect', exact: true }).click();
  assert.equal(await page.locator('.result-question').count(), 1, 'incorrect filter should show one incorrect response');
  await page.getByRole('button', { name: 'Unanswered', exact: true }).click();
  assert.equal(await page.locator('.result-question').count(), 98, 'unanswered filter should show unanswered questions');
  await page.getByRole('button', { name: 'Correct', exact: true }).click();
  assert.equal(await page.locator('.result-question').count(), 1, 'correct filter should show one correct response');
  await page.getByRole('button', { name: 'Marked', exact: true }).click();
  assert.equal(await page.locator('.result-question').count(), 1, 'marked filter should use saved mock review marks');
  await page.getByRole('button', { name: 'All', exact: true }).click();
  await page.goto('http://127.0.0.1:4179/questions?q=GNSS');
  await page.getByRole('heading', { name: 'Question bank' }).waitFor();
  assert.match(await page.locator('.results-toolbar').innerText(), /matching records/);
  const firstQuestion = page.locator('.question-card').first();
  await assertOptionReadability(firstQuestion.locator('.option-list li'), 'question bank options');
  await firstQuestion.getByRole('button', { name: 'Bookmark question' }).click();
  await page.goto('http://127.0.0.1:4179/bookmarks');
  await page.getByRole('heading', { name: 'Saved questions' }).waitFor();
  assert.ok(await page.locator('.question-card').count() >= 1, 'bookmark should persist and display');

  await page.goto('http://127.0.0.1:4179/questions?q=GNSS');
  await page.getByRole('button', { name: /Practice filtered/ }).click();
  await page.getByText('Practice session · answers reveal immediately').waitFor();
  await assertOptionReadability(page.locator('.practice-options .exam-option'), 'practice options');
  await page.locator('.practice-options .exam-option').first().click();
  await page.reload();
  await page.getByText('Practice session · answers reveal immediately').waitFor();
  assert.equal(await page.locator('.practice-options input:checked').count(), 1, 'practice response should persist');

  await page.setViewportSize({ width: 768, height: 900 });
  await page.goto('http://127.0.0.1:4179/mocks');
  await page.getByRole('heading', { name: 'Mock examinations' }).waitFor();
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth), false, 'tablet page should not have horizontal overflow');

  for (const width of [360, 390, 430, 768, 1024, 1366, 1440]) {
    await page.setViewportSize({ width, height: width < 700 ? 800 : 900 });
    const routes = width === 390 ? ['/', '/mocks', '/questions', '/syllabus', '/revision', '/bookmarks', '/progress', '/about'] : ['/'];
    for (const route of routes) {
      await page.goto(`http://127.0.0.1:4179${route}`, { waitUntil: 'domcontentloaded' });
      await page.locator('body').waitFor();
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth), false, `${route} has horizontal overflow at ${width}px`);
    }
    if ([390, 768, 1440].includes(width)) for (const route of ['/learn', '/knowledge', '/formulas']) {
      await page.goto(`http://127.0.0.1:4179${route}`, { waitUntil: 'domcontentloaded' });
      await page.locator('body').waitFor();
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth), false, `${route} has horizontal overflow at ${width}px`);
    }
  }

  await page.goto('http://127.0.0.1:4179/formulas');
  await page.locator('.formula-card').first().waitFor();
  assert.equal(await page.locator('.formula-card').count(), formulaData.formulas.length, 'formula library should render every structured formula record');
  await page.locator('.formula-card .katex').first().waitFor();
  const renderedMath = await page.locator('.formula-card .katex').count();
  assert.ok(renderedMath >= 10, `formula library should render equations through KaTeX (found ${renderedMath})`);
  await page.getByRole('button', { name: /Copy LaTeX/ }).first().click();
  await page.getByLabel('Topic').selectOption('2.3');
  assert.ok(await page.locator('.formula-card').count() >= 1, 'formula topic filter should find the photogrammetric parallax formula');
  await page.getByLabel('Topic').selectOption('');
  await page.goto('http://127.0.0.1:4179/questions?q=Photos%20taken%20from%201%2C500%20m%20above%20datum');
  const parallaxCard = page.locator('#q-SRC01700');
  await parallaxCard.waitFor();
  await parallaxCard.getByRole('button', { name: 'Show answer' }).click();
  assert.match(await parallaxCard.innerText(), /D\. 21\.3 m/);
  await parallaxCard.locator('.katex').first().waitFor();
  assert.ok(await parallaxCard.locator('.katex').count() > 0, 'parallax calculation should render through KaTeX');
  assert.equal(await parallaxCard.locator('.answer-section h3').filter({ hasText: 'Correct answer' }).count(), 1, 'answer should appear once');
  await parallaxCard.getByRole('button', { name: 'Hide answer' }).click();
  assert.equal(await parallaxCard.locator('.answer-section').count(), 0, 'study answer should hide on request');

  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('http://127.0.0.1:4179/');
  const menu = page.getByRole('button', { name: 'Open navigation' });
  await menu.click();
  await page.getByRole('navigation', { name: 'Mobile navigation' }).getByRole('link', { name: 'Syllabus' }).click();
  await page.getByRole('heading', { name: 'Syllabus explorer' }).waitFor();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth);
  assert.equal(overflow, false, 'mobile page should not have horizontal overflow');

  await page.goto('http://127.0.0.1:4179/mocks');
  await page.locator('.mock-action').nth(1).click();
  await page.getByRole('heading', { name: 'Question navigator' }).waitFor();
  await page.evaluate(() => {
    const key = 'nec-geomatics-user-state-v1';
    const state = JSON.parse(localStorage.getItem(key) ?? '{}');
    const attempt = state.attempts.find((item) => item.status === 'in-progress');
    if (!attempt) throw new Error('No active mock attempt found for auto-submit test.');
    attempt.deadlineAt = Date.now() - 1;
    localStorage.setItem(key, JSON.stringify(state));
  });
  await page.reload();
  await page.getByRole('heading', { name: 'Examination result' }).waitFor({ timeout: 15000 });
  assert.match(await page.locator('.result-score-meta').innerText(), /Automatically submitted/);
  await page.evaluate(() => localStorage.setItem('nec-geomatics-user-state-v1', '{malformed'));
  await page.reload();
  await page.getByText(/Saved local progress could not be read/).waitFor();
  page.once('dialog', (dialog) => dialog.accept());
  await page.getByRole('button', { name: 'Start fresh' }).click();
  await page.locator('.storage-warning').waitFor({ state: 'hidden' });

  assert.deepEqual(errors, [], `browser errors: ${errors.join(' | ')}`);
  console.log('PASS: data load, mock launch, exam workflow, KaTeX formulas, verified parallax calculation, formula topic filtering, single answer display/toggle, all library routes, viewport overflow, bookmarks, and storage recovery.');
} finally {
  if (browser) await browser.close();
  server.kill();
}

