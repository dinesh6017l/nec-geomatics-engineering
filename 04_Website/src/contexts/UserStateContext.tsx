import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';
import type { ExamAttempt, StoredUserState } from '../types';
import { emptyUserState, readUserState, writeUserState } from '../services/storage';

interface UserStateContextValue extends StoredUserState {
  storageWarning: string | null;
  toggleBookmark: (id: string) => void;
  toggleDifficult: (id: string) => void;
  saveAttempt: (attempt: ExamAttempt) => void;
  startAttempt: (mockId: string, durationMinutes: number) => ExamAttempt;
  completeAttempt: (attempt: ExamAttempt, autoSubmitted?: boolean) => ExamAttempt;
  setPracticeQueue: (ids: string[]) => void;
  savePracticeAnswer: (questionId: string, optionIndex: number) => void;
  setLastVisitedSubtopic: (id: string | null) => void;
  toggleRevisionDone: (id: string) => void;
  clearLocalProgress: () => void;
}

const Context = createContext<UserStateContextValue | null>(null);

export function UserStateProvider({ children }: { children: ReactNode }) {
  const initial = useMemo(() => readUserState(), []);
  const [state, setState] = useState<StoredUserState>(initial.state);
  const [storageWarning, setStorageWarning] = useState<string | null>(initial.warning);

  useEffect(() => {
    if (initial.warning && state === initial.state) return;
    setStorageWarning(writeUserState(state));
  }, [state, initial.warning, initial.state]);

  useEffect(() => {
    const onStorage = (event: StorageEvent) => {
      if (event.key !== 'nec-geomatics-user-state-v1') return;
      const restored = readUserState();
      setState(restored.state);
      setStorageWarning(restored.warning ?? (event.newValue ? null : 'Saved local progress was cleared in another browser tab.'));
    };
    window.addEventListener('storage', onStorage);
    return () => window.removeEventListener('storage', onStorage);
  }, []);

  const toggleBookmark = useCallback((id: string) => setState((current) => ({
    ...current,
    bookmarks: current.bookmarks.includes(id) ? current.bookmarks.filter((item) => item !== id) : [...current.bookmarks, id],
  })), []);
  const toggleDifficult = useCallback((id: string) => setState((current) => ({
    ...current,
    difficultQuestionIds: current.difficultQuestionIds.includes(id) ? current.difficultQuestionIds.filter((item) => item !== id) : [...current.difficultQuestionIds, id],
  })), []);
  const saveAttempt = useCallback((attempt: ExamAttempt) => setState((current) => ({
    ...current,
    attempts: [...current.attempts.filter((item) => item.id !== attempt.id), attempt].sort((a, b) => b.startedAt - a.startedAt),
  })), []);
  const startAttempt = useCallback((mockId: string, durationMinutes: number) => {
    const now = Date.now();
    const attempt: ExamAttempt = {
      id: crypto.randomUUID(), mockId, status: 'in-progress', startedAt: now,
      deadlineAt: now + durationMinutes * 60_000, endedAt: null, answers: {}, reviewIds: [], autoSubmitted: false,
    };
    setState((current) => ({ ...current, attempts: [attempt, ...current.attempts] }));
    return attempt;
  }, []);
  const completeAttempt = useCallback((attempt: ExamAttempt, autoSubmitted = false) => {
    const completed: ExamAttempt = { ...attempt, status: 'completed', endedAt: Date.now(), autoSubmitted };
    setState((current) => ({
      ...current,
      attempts: [...current.attempts.filter((item) => item.id !== completed.id), completed].sort((a, b) => b.startedAt - a.startedAt),
    }));
    return completed;
  }, []);
  const setPracticeQueue = useCallback((ids: string[]) => setState((current) => ({ ...current, practiceQueue: ids })), []);
  const savePracticeAnswer = useCallback((questionId: string, optionIndex: number) => setState((current) => ({ ...current, practiceAnswers: { ...current.practiceAnswers, [questionId]: optionIndex } })), []);
  const setLastVisitedSubtopic = useCallback((id: string | null) => setState((current) => ({ ...current, lastVisitedSubtopic: id })), []);
  const toggleRevisionDone = useCallback((id: string) => setState((current) => ({
    ...current,
    revisionDone: current.revisionDone.includes(id) ? current.revisionDone.filter((item) => item !== id) : [...current.revisionDone, id],
  })), []);
  const clearLocalProgress = useCallback(() => {
    const fresh = emptyUserState();
    setState(fresh);
  }, []);

  const value: UserStateContextValue = {
    ...state, storageWarning, toggleBookmark, toggleDifficult, saveAttempt, startAttempt,
    completeAttempt, setPracticeQueue, savePracticeAnswer, setLastVisitedSubtopic, toggleRevisionDone, clearLocalProgress,
  };
  return <Context.Provider value={value}>{children}</Context.Provider>;
}

export function useUserState(): UserStateContextValue {
  const value = useContext(Context);
  if (!value) throw new Error('useUserState must be used inside UserStateProvider.');
  return value;
}
