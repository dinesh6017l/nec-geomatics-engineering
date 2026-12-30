import type {
  AppData,
  DatasetMeta,
  ExamConfiguration,
  FormulaRecord,
  MockTest,
  Question,
  RevisionNote,
  SyllabusChapter,
} from '../types';

async function getJson<T>(name: string): Promise<T> {
  const response = await fetch(`${import.meta.env.BASE_URL}data/${name}`);
  if (!response.ok) throw new Error(`Could not load ${name} (${response.status}).`);
  return (await response.json()) as T;
}

export async function loadAppData(): Promise<AppData> {
  const [questions, syllabusData, mocks, examConfig, revision, formulasData, meta] = await Promise.all([
    getJson<Question[]>('questions.json'),
    getJson<{ chapters: SyllabusChapter[] }>('syllabus.json'),
    getJson<MockTest[]>('mock-tests.json'),
    getJson<ExamConfiguration>('exam-config.json'),
    getJson<RevisionNote[]>('revision.json'),
    getJson<{ formulas: FormulaRecord[] }>('formulas.json'),
    getJson<DatasetMeta>('dataset-meta.json'),
  ]);

  const ids = new Set(questions.map((question) => question.id));
  if (ids.size !== questions.length) throw new Error('Question data contains duplicate IDs.');
  if (syllabusData.chapters.length !== 10) throw new Error('Syllabus data must contain 10 official chapters.');
  if (syllabusData.chapters.reduce((sum, chapter) => sum + chapter.subtopics.length, 0) !== 60) {
    throw new Error('Syllabus data must contain 60 official subtopics.');
  }
  const formulaIds = new Set(formulasData.formulas.map((formula) => formula.id));
  if (formulaIds.size !== formulasData.formulas.length) throw new Error('Formula data contains duplicate IDs.');
  if (formulasData.formulas.some((formula) => !formula.formula || !formula.title || !syllabusData.chapters[formula.chapter - 1]?.subtopics.some((subtopic) => subtopic.number === formula.subtopic))) {
    throw new Error('Formula data contains an empty expression or invalid syllabus relationship.');
  }
  for (const mock of mocks) {
    const missing = mock.questionIds.find((id) => !ids.has(id));
    if (missing) throw new Error(`${mock.id} refers to missing question ${missing}.`);
    if (mock.questionIds.length !== examConfig.questionsPerMock) {
      throw new Error(`${mock.id} has ${mock.questionIds.length} items; expected ${examConfig.questionsPerMock}.`);
    }
    const testQuestions = mock.questionIds.map((id) => questions.find((question) => question.id === id));
    if (testQuestions.some((question) => !question || !question.answerAvailable || question.options.length !== 4 || question.mappingStatus !== 'mapped')) {
      throw new Error(`${mock.id} contains a missing-key, malformed, or unclassified exam item.`);
    }
    const chapters = new Map<number, number>();
    const subtopics = new Set<string>();
    for (const question of testQuestions) {
      if (!question || question.chapterNumber === null || !question.subtopicNumber || !question.officialCode) continue;
      chapters.set(question.chapterNumber, (chapters.get(question.chapterNumber) ?? 0) + 1);
      subtopics.add(question.subtopicNumber);
    }
    if (chapters.size !== 10) throw new Error(`${mock.id} does not include all ten chapters.`);
    for (let chapter = 1; chapter <= 10; chapter += 1) {
      if (chapters.get(chapter) !== examConfig.chapterDistribution[String(chapter)]) throw new Error(`${mock.id} violates the configured chapter distribution.`);
    }
    if (subtopics.size !== 60) throw new Error(`${mock.id} does not cover all 60 syllabus subtopics.`);
  }

  return { questions, syllabus: syllabusData.chapters, mocks, examConfig, revision, formulas: formulasData.formulas, meta };
}
