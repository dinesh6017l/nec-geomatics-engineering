import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import type { AppData } from '../../types';
import { useUserState } from '../../contexts/UserStateContext';
import { getIncorrectQuestionIds } from '../../utils/results';
import { PageHeading } from '../../components/PageHeading';
import { EmptyState } from '../../components/Notice';
import { QuestionCard } from '../question-bank/QuestionCard';

export function BookmarksPage({ data }: { data: AppData }) {
  const [tab, setTab] = useState<'bookmarked' | 'difficult' | 'incorrect'>('bookmarked');
  const { bookmarks, difficultQuestionIds, attempts, practiceAnswers } = useUserState();
  const incorrect = useMemo(() => [...new Set([...getIncorrectQuestionIds(attempts, data.questions), ...data.questions.filter((question) => practiceAnswers[question.id] !== undefined && practiceAnswers[question.id] !== question.correctIndex).map((question) => question.id)])], [attempts, data.questions, practiceAnswers]);
  const ids = tab === 'bookmarked' ? bookmarks : tab === 'difficult' ? difficultQuestionIds : incorrect;
  const questions = ids.map((id) => data.questions.find((question) => question.id === id)).filter((question) => question !== undefined);
  return <div className="content-wrap">
    <PageHeading eyebrow="Personal study space" title="Saved questions" description="Bookmarks, personally marked difficult items, and questions answered incorrectly in completed local attempts." />
    <div className="segmented-control saved-tabs" role="tablist" aria-label="Saved question categories"><button role="tab" aria-selected={tab === 'bookmarked'} className={tab === 'bookmarked' ? 'active' : ''} onClick={() => setTab('bookmarked')}>Bookmarks ({bookmarks.length})</button><button role="tab" aria-selected={tab === 'difficult'} className={tab === 'difficult' ? 'active' : ''} onClick={() => setTab('difficult')}>Difficult ({difficultQuestionIds.length})</button><button role="tab" aria-selected={tab === 'incorrect'} className={tab === 'incorrect' ? 'active' : ''} onClick={() => setTab('incorrect')}>Incorrect ({incorrect.length})</button></div>
    {!questions.length ? <EmptyState title="Nothing saved in this group yet">Use the bookmark and flag controls in the <Link to="/questions">question bank</Link>, or complete a mock and review errors.</EmptyState> : <div className="question-results">{questions.map((question) => <QuestionCard key={question.id} question={question} compact />)}</div>}
  </div>;
}
