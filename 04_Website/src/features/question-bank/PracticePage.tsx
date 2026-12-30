import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import type { AppData, Question } from '../../types';
import { useUserState } from '../../contexts/UserStateContext';
import { EmptyState } from '../../components/Notice';
import { QuestionCard } from './QuestionCard';

export function PracticePage({ data }: { data: AppData }) {
  const { practiceQueue, practiceAnswers, setPracticeQueue, savePracticeAnswer } = useUserState();
  const [index, setIndex] = useState(0);
  const questions = useMemo(() => practiceQueue.map((id) => data.questions.find((question) => question.id === id)).filter((question): question is Question => question !== undefined && question.answerAvailable && question.options.length === 4), [practiceQueue, data.questions]);
  if (!questions.length) return <div className="content-wrap"><EmptyState title="No practice session is active">Select a chapter, subtopic, or filtered question set first.<div className="empty-actions"><Link className="button button-dark" to="/questions">Open question bank</Link><Link className="button button-outline" to="/syllabus">Explore syllabus</Link></div></EmptyState></div>;
  const current = questions[Math.min(index, questions.length - 1)];
  const selected = practiceAnswers[current.id];
  const correctCount = questions.filter((question) => practiceAnswers[question.id] === question.correctIndex).length;
  const choose = (option: number) => savePracticeAnswer(current.id, option);
  const finish = () => setPracticeQueue([]);
  return <div className="content-wrap practice-page">
    <div className="practice-topline"><Link to="/questions">← Question bank</Link><span>Practice session · answers reveal immediately</span></div>
    <div className="practice-progress"><span>{index + 1} of {questions.length}</span><span>{questions.filter((question) => practiceAnswers[question.id] !== undefined).length} answered · {correctCount} correct so far</span></div>
    <QuestionCard question={current} compact />
    <fieldset className="practice-options"><legend>Choose an answer</legend>{current.options.map((option, optionIndex) => <label key={`${current.id}-${optionIndex}`} className={`exam-option ${selected === optionIndex ? 'exam-option-selected' : ''} ${selected !== undefined && optionIndex === current.correctIndex ? 'exam-option-correct' : ''} ${selected !== undefined && optionIndex === selected && optionIndex !== current.correctIndex ? 'exam-option-selected-wrong' : ''}`}><input type="radio" name={`practice-${current.id}`} checked={selected === optionIndex} onChange={() => choose(optionIndex)} /><span className="option-letter">{String.fromCharCode(65 + optionIndex)}.</span><span className="option-text">{option}</span></label>)}</fieldset>
    {selected !== undefined && <div className="answer-notes practice-feedback"><strong>{selected === current.correctIndex ? 'Correct.' : `Not quite. Correct answer: ${String.fromCharCode(65 + (current.correctIndex ?? 0))}. ${current.correctAnswer ?? ''}`}</strong>{current.simpleExplanation && <p>{current.simpleExplanation}</p>}{current.formula && <p><strong>Formula / rule:</strong> {current.formula}</p>}{current.examTip && <p><strong>Exam tip:</strong> {current.examTip}</p>}</div>}
    <div className="exam-navigation"><button className="button button-outline" type="button" disabled={index === 0} onClick={() => setIndex((value) => value - 1)}><ChevronLeft size={16} /> Previous</button><button className="button button-outline" type="button" onClick={finish}>End session</button><button className="button button-dark" type="button" disabled={index === questions.length - 1} onClick={() => setIndex((value) => value + 1)}>Next <ChevronRight size={16} /></button></div>
  </div>;
}
