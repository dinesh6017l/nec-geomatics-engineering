import type { ExamAttempt, StoredUserState } from '../types';

const KEY = 'nec-geomatics-user-state-v1';

export function emptyUserState(): StoredUserState {
  return {
    schemaVersion: 1,
    bookmarks: [],
    difficultQuestionIds: [],
    attempts: [],
    practiceQueue: [],
    practiceAnswers: {},
    lastVisitedSubtopic: null,
    revisionDone: [],
  };
}

function isAttempt(value: unknown): value is ExamAttempt {
  if (!value || typeof value !== 'object') return false;
  const attempt = value as Partial<ExamAttempt>;
  return typeof attempt.id === 'string'
    && typeof attempt.mockId === 'string'
    && (attempt.status === 'in-progress' || attempt.status === 'completed')
    && typeof attempt.startedAt === 'number'
    && typeof attempt.deadlineAt === 'number'
    && typeof attempt.answers === 'object'
    && attempt.answers !== null
    && Object.values(attempt.answers).every((answer) => typeof answer === 'number' && Number.isInteger(answer) && answer >= 0 && answer <= 3)
    && Array.isArray(attempt.reviewIds)
    && attempt.reviewIds.every((id) => typeof id === 'string')
    && (attempt.endedAt === null || typeof attempt.endedAt === 'number');
}

export function readUserState(): { state: StoredUserState; warning: string | null } {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return { state: emptyUserState(), warning: null };
    const parsed: unknown = JSON.parse(raw);
    if (!parsed || typeof parsed !== 'object') throw new Error('Stored progress is not an object.');
    const value = parsed as Partial<StoredUserState>;
    if (value.schemaVersion !== 1) throw new Error('Stored progress uses an unsupported version.');
    const attempts = Array.isArray(value.attempts) ? value.attempts.filter(isAttempt) : [];
    const strings = (input: unknown): string[] => Array.isArray(input) ? input.filter((x): x is string => typeof x === 'string') : [];
    return {
      state: {
        schemaVersion: 1,
        bookmarks: strings(value.bookmarks),
        difficultQuestionIds: strings(value.difficultQuestionIds),
        attempts,
        practiceQueue: strings(value.practiceQueue),
        practiceAnswers: value.practiceAnswers && typeof value.practiceAnswers === 'object' && !Array.isArray(value.practiceAnswers)
          ? Object.fromEntries(Object.entries(value.practiceAnswers).filter((entry): entry is [string, number] => typeof entry[1] === 'number' && Number.isInteger(entry[1]) && entry[1] >= 0))
          : {},
        lastVisitedSubtopic: typeof value.lastVisitedSubtopic === 'string' ? value.lastVisitedSubtopic : null,
        revisionDone: strings(value.revisionDone),
      },
      warning: null,
    };
  } catch (error) {
    console.warn('Local study data could not be read; starting with an empty local profile.', error);
    return { state: emptyUserState(), warning: 'Saved local progress could not be read. The app has opened a fresh profile; export or repair browser storage before clearing it if you need the old data.' };
  }
}

export function writeUserState(state: StoredUserState): string | null {
  try {
    localStorage.setItem(KEY, JSON.stringify(state));
    return null;
  } catch (error) {
    console.warn('Local study data could not be saved.', error);
    return 'Browser storage is unavailable or full. Your most recent changes may not survive a refresh.';
  }
}
