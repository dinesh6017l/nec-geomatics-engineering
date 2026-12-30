export type QuestionType =
  | 'Conceptual'
  | 'Definition'
  | 'Technical principle'
  | 'Instrumentation'
  | 'Surveying procedure'
  | 'Formula-based'
  | 'Numerical calculation'
  | 'Standards and specifications'
  | 'Technical comparison'
  | 'Application of technical knowledge';

export type Difficulty = 'Easy' | 'Moderate' | 'Difficult' | 'Advanced';
export type AttemptStatus = 'in-progress' | 'completed';

export interface Question {
  id: string;
  sourceRow: number | null;
  question: string;
  options: string[];
  correctIndex: number | null;
  correctAnswer: string | null;
  simpleExplanation: string;
  technicalExplanation: string;
  otherOptionsExplanation: string;
  formula: string;
  memoryTrick: string;
  examTip: string;
  chapterNumber: number | null;
  chapterTitle: string | null;
  chapterCode: string | null;
  subtopicNumber: string | null;
  subtopicTitle: string | null;
  officialCode: string | null;
  questionType: QuestionType;
  difficulty: Difficulty;
  source: string;
  sourceLabel: string;
  generated: boolean;
  recovered: boolean;
  isNumerical: boolean;
  answerAvailable: boolean;
  explanationAvailable: boolean;
  mappingConfidence: 'high' | 'medium' | 'low';
  mappingStatus: 'mapped' | 'needs-review';
  validationStatus: string;
  reviewFlag: string;
  sourceExplanation: string;
}

export interface SyllabusSubtopic {
  number: string;
  title: string;
  code: string;
  description: string;
  questionCount: number;
  collectedCount: number;
  generatedCount: number;
  coverageStatus: string;
}

export interface SyllabusChapter {
  number: number;
  title: string;
  code: string;
  subtopics: SyllabusSubtopic[];
}

export interface MockTest {
  id: string;
  name: string;
  questionIds: string[];
  questionCount: number;
  totalMarks: number;
  marksPerQuestion: number;
  chapterCounts: Record<string, number>;
  subtopicCounts: Record<string, number>;
  difficultyDistribution: Record<string, number>;
  numericalCount: number;
  sourceDistribution: Record<string, number>;
}

export interface ExamConfiguration {
  questionsPerMock: number;
  totalMarks: number;
  marksPerQuestion: number;
  durationMinutes: number;
  durationProvisional: boolean;
  negativeMarking: number;
  patternStatus: string;
  patternSources: { title: string; url: string }[];
  chapterDistribution: Record<string, number>;
  subtopicsPerChapter: number;
  defaultMockIds: string[];
}

export interface RevisionNote {
  area: string;
  concept: string;
  rule: string;
  memoryTrick: string;
  examTip: string;
  source: string;
}

export interface FormulaReference {
  title: string;
  url: string;
}

export interface FormulaRecord {
  id: string;
  title: string;
  chapter: number;
  subtopic: string;
  formula: string;
  vars: string;
  use: string;
  example: string;
  caution: string;
  assumptions: string;
  application: string;
  derivation: string;
  limitations: string;
  related: string;
  keywords: string[];
  references: FormulaReference[];
  reviewStatus: string;
}

export interface DatasetMeta {
  questionCount: number;
  mappedQuestionCount: number;
  reviewQuestionCount: number;
  generatedQuestionCount: number;
  chapterCount: number;
  subtopicCount: number;
  mockCount: number;
  sourceCounts: Record<string, number>;
  generatedAt: string;
  dataOrigin: string;
}

export interface AppData {
  questions: Question[];
  syllabus: SyllabusChapter[];
  mocks: MockTest[];
  examConfig: ExamConfiguration;
  revision: RevisionNote[];
  formulas: FormulaRecord[];
  meta: DatasetMeta;
}

export interface ExamAttempt {
  id: string;
  mockId: string;
  status: AttemptStatus;
  startedAt: number;
  deadlineAt: number;
  endedAt: number | null;
  answers: Record<string, number>;
  reviewIds: string[];
  autoSubmitted: boolean;
}

export interface StoredUserState {
  schemaVersion: 1;
  bookmarks: string[];
  difficultQuestionIds: string[];
  attempts: ExamAttempt[];
  practiceQueue: string[];
  practiceAnswers: Record<string, number>;
  lastVisitedSubtopic: string | null;
  revisionDone: string[];
}

export interface ExamResults {
  score: number;
  total: number;
  correct: number;
  incorrect: number;
  unanswered: number;
  accuracy: number;
  elapsedSeconds: number;
  chapterStats: { chapterNumber: number; chapterTitle: string; correct: number; total: number; accuracy: number }[];
  subtopicStats: { subtopicNumber: string; subtopicTitle: string; correct: number; total: number; accuracy: number }[];
  difficultyStats: { difficulty: Difficulty; correct: number; total: number; accuracy: number }[];
}
