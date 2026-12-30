import type { ExamAttempt, ExamResults, Question } from '../types';

export function calculateResults(attempt: ExamAttempt, questions: Question[]): ExamResults {
  const chapter = new Map<number, { title: string; correct: number; total: number }>();
  const subtopic = new Map<string, { title: string; correct: number; total: number }>();
  const difficulty = new Map<Question['difficulty'], { correct: number; total: number }>();
  let correct = 0;
  let incorrect = 0;
  let unanswered = 0;
  for (const question of questions) {
    const selected = attempt.answers[question.id];
    const isCorrect = selected !== undefined && selected === question.correctIndex;
    if (selected === undefined) unanswered += 1;
    else if (isCorrect) correct += 1;
    else incorrect += 1;
    if (question.chapterNumber !== null) {
      const current = chapter.get(question.chapterNumber) ?? { title: question.chapterTitle ?? `Chapter ${question.chapterNumber}`, correct: 0, total: 0 };
      current.total += 1;
      current.correct += Number(isCorrect);
      chapter.set(question.chapterNumber, current);
    }
    if (question.subtopicNumber) {
      const current = subtopic.get(question.subtopicNumber) ?? { title: question.subtopicTitle ?? question.subtopicNumber, correct: 0, total: 0 };
      current.total += 1;
      current.correct += Number(isCorrect);
      subtopic.set(question.subtopicNumber, current);
    }
    const currentDifficulty = difficulty.get(question.difficulty) ?? { correct: 0, total: 0 };
    currentDifficulty.total += 1;
    currentDifficulty.correct += Number(isCorrect);
    difficulty.set(question.difficulty, currentDifficulty);
  }
  const total = questions.length;
  const elapsedSeconds = Math.max(0, Math.floor(((attempt.endedAt ?? Date.now()) - attempt.startedAt) / 1000));
  return {
    score: correct,
    total,
    correct,
    incorrect,
    unanswered,
    accuracy: total ? Math.round((correct / total) * 100) : 0,
    elapsedSeconds,
    chapterStats: [...chapter.entries()].sort(([a], [b]) => a - b).map(([chapterNumber, item]) => ({ chapterNumber, chapterTitle: item.title, correct: item.correct, total: item.total, accuracy: item.total ? Math.round(item.correct / item.total * 100) : 0 })),
    subtopicStats: [...subtopic.entries()].sort(([a], [b]) => a.localeCompare(b, undefined, { numeric: true })).map(([subtopicNumber, item]) => ({ subtopicNumber, subtopicTitle: item.title, correct: item.correct, total: item.total, accuracy: item.total ? Math.round(item.correct / item.total * 100) : 0 })),
    difficultyStats: [...difficulty.entries()].map(([level, item]) => ({ difficulty: level, correct: item.correct, total: item.total, accuracy: item.total ? Math.round(item.correct / item.total * 100) : 0 })),
  };
}

export function formatDuration(seconds: number): string {
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const remainder = seconds % 60;
  return hours > 0
    ? `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${remainder.toString().padStart(2, '0')}`
    : `${minutes.toString().padStart(2, '0')}:${remainder.toString().padStart(2, '0')}`;
}

export function getIncorrectQuestionIds(attempts: ExamAttempt[], questions: Question[]): string[] {
  const questionMap = new Map(questions.map((question) => [question.id, question]));
  const incorrect = new Set<string>();
  for (const attempt of attempts.filter((item) => item.status === 'completed')) {
    for (const id of Object.keys(attempt.answers)) {
      const question = questionMap.get(id);
      if (question && attempt.answers[id] !== question.correctIndex) incorrect.add(id);
    }
  }
  return [...incorrect];
}
