import { useMemo, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import type { AppData } from '../../types';
import { useUserState } from '../../contexts/UserStateContext';
import { calculateResults, formatDuration } from '../../utils/results';
import { PageHeading } from '../../components/PageHeading';
import { EmptyState, Notice } from '../../components/Notice';
import { QuestionReview } from '../../components/QuestionReview';
import { MathText } from '../../components/MathText';

export function ResultsPage({ data }: { data: AppData }) {
  const { attemptId = '' } = useParams();
  const { attempts, setPracticeQueue } = useUserState();
  const navigate = useNavigate();
  const [reviewFilter, setReviewFilter] = useState<'all' | 'incorrect' | 'unanswered' | 'correct' | 'marked'>('all');
  const attempt = attempts.find((item) => item.id === attemptId);
  const mock = attempt ? data.mocks.find((item) => item.id === attempt.mockId) : undefined;
  const questions = useMemo(() => (mock?.questionIds ?? []).map((id) => data.questions.find((item) => item.id === id)).filter((item) => item !== undefined), [data.questions, mock]);
  if (!attempt || !mock) return <div className="content-wrap"><EmptyState title="Result not found">This result may have been cleared from local browser storage. <Link to="/mocks">Open mock examinations</Link>.</EmptyState></div>;
  if (attempt.status === 'in-progress') return <div className="content-wrap"><Notice>Your attempt is still in progress.</Notice><Link className="button button-dark" to={`/exam/${mock.id}?attemptId=${encodeURIComponent(attempt.id)}`}>Resume examination</Link></div>;
  const result = calculateResults(attempt, questions);
  const review = questions.filter((question) => {
    const selected = attempt.answers[question.id];
    const incorrect = selected !== undefined && selected !== question.correctIndex;
    const correct = selected !== undefined && selected === question.correctIndex;
    const marked = attempt.reviewIds.includes(question.id);
    if (reviewFilter === 'incorrect') return incorrect;
    if (reviewFilter === 'unanswered') return selected === undefined;
    if (reviewFilter === 'correct') return correct;
    if (reviewFilter === 'marked') return marked;
    return true;
  });
  const retryIncorrect = () => {
    const ids = questions.filter((question) => attempt.answers[question.id] !== undefined && attempt.answers[question.id] !== question.correctIndex).map((question) => question.id);
    setPracticeQueue(ids); navigate('/practice');
  };
  return <div className="content-wrap results-page">
    <PageHeading eyebrow={`${mock.name} · completed ${attempt.endedAt ? new Date(attempt.endedAt).toLocaleString() : ''}`} title="Examination result" description="Review your responses, explanations and chapter coverage." action={<button className="button button-outline" type="button" onClick={retryIncorrect} disabled={result.incorrect === 0}>Retry incorrect questions</button>} />
    <div className="result-score-line"><div><strong>{result.score}</strong><span> / {result.total} marks</span></div><div className="result-score-meta"><span>{result.accuracy}% accuracy</span><span>{formatDuration(result.elapsedSeconds)} used</span>{attempt.autoSubmitted && <span>Automatically submitted at time limit</span>}</div></div>
    <div className="result-counts"><div><strong>{result.correct}</strong><span>Correct</span></div><div><strong>{result.incorrect}</strong><span>Incorrect</span></div><div><strong>{result.unanswered}</strong><span>Unanswered</span></div></div>
    <section className="section-block"><div className="section-heading"><div><p className="eyebrow">Performance</p><h2>Chapter-wise</h2></div></div><div className="performance-table-wrap"><table className="data-table"><thead><tr><th>Chapter</th><th>Correct</th><th>Questions</th><th>Accuracy</th></tr></thead><tbody>{result.chapterStats.map((row) => <tr key={row.chapterNumber}><td><span className="mono-tag">{String(row.chapterNumber).padStart(2, '0')}</span> {row.chapterTitle}</td><td>{row.correct}</td><td>{row.total}</td><td><span className="accuracy-track"><i style={{ width: `${row.accuracy}%` }} /></span>{row.accuracy}%</td></tr>)}</tbody></table></div></section>
    <section className="section-block"><div className="section-heading"><div><p className="eyebrow">Coverage</p><h2>Subtopic performance</h2></div></div><div className="performance-table-wrap"><table className="data-table"><thead><tr><th>Subtopic</th><th>Correct</th><th>Questions</th><th>Accuracy</th></tr></thead><tbody>{result.subtopicStats.map((row) => <tr key={row.subtopicNumber}><td><span className="mono-tag">{row.subtopicNumber}</span> {row.subtopicTitle}</td><td>{row.correct}</td><td>{row.total}</td><td>{row.accuracy}%</td></tr>)}</tbody></table></div></section>
    {result.difficultyStats.length > 0 && <section className="section-block"><div className="section-heading"><div><p className="eyebrow">Question level</p><h2>Difficulty-wise</h2></div></div><div className="inline-stat-list">{result.difficultyStats.map((row) => <div key={row.difficulty}><strong>{row.difficulty}</strong><span>{row.correct}/{row.total} correct · {row.accuracy}%</span></div>)}</div></section>}
    <section className="section-block result-review-section">
      <div className="section-heading">
        <div><p className="eyebrow">Review answers</p><h2>Question-by-question</h2></div>
        <div className="segmented-control" role="group" aria-label="Filter review questions">
          {(['all', 'incorrect', 'unanswered', 'correct', 'marked'] as const).map((filter) => <button key={filter} type="button" className={reviewFilter === filter ? 'active' : ''} onClick={() => setReviewFilter(filter)}>{filter === 'all' ? 'All' : filter === 'incorrect' ? 'Incorrect' : filter === 'unanswered' ? 'Unanswered' : filter === 'correct' ? 'Correct' : 'Marked'}</button>)}
        </div>
      </div>
      <div className="result-question-list">{review.map((question) => {
        const selected = attempt.answers[question.id];
        const correct = selected !== undefined && selected === question.correctIndex;
        const selectedText = selected === undefined ? undefined : question.options[selected];
        const correctText = question.correctIndex === null ? undefined : question.options[question.correctIndex];
        const outcomeClass = selected === undefined ? 'result-unanswered' : correct ? 'result-correct' : 'result-wrong';
        return <article className={`result-question ${outcomeClass}`} key={question.id}>
          <div className="result-question-label"><span className="mono-tag">{question.id}</span><span>{question.officialCode}</span><span>{question.chapterNumber ? `Chapter ${question.chapterNumber}: ${question.chapterTitle}` : 'Chapter unclassified'}</span><span>{selected === undefined ? 'Not Answered' : correct ? 'Correct' : 'Incorrect'}</span>{attempt.reviewIds.includes(question.id) && <span>Marked</span>}</div>
          <h3><MathText text={question.question}/></h3>
          <div className="result-review-options" role="list" aria-label="Answer options">
            {question.options.map((option, optionIndex) => {
              const isSelected = selected === optionIndex;
              const isCorrectOption = question.correctIndex === optionIndex;
              const optionClass = isCorrectOption ? 'review-option-correct' : isSelected ? 'review-option-selected-wrong' : '';
              const marker = isSelected && isCorrectOption ? 'Selected and correct' : isCorrectOption ? 'Correct answer' : isSelected ? 'Your answer' : '';
              return <div className={`result-review-option ${optionClass}`} role="listitem" key={`${question.id}-review-${optionIndex}`}>
                <span className="option-letter">{String.fromCharCode(65 + optionIndex)}.</span>
                <span className="option-text"><MathText text={option}/></span>
                {marker && <span className="result-review-marker">{marker}</span>}
              </div>;
            })}
          </div>
          <div className="answer-comparison">
            <p><strong>Your answer:</strong><span className="answer-choice-code">{selected === undefined || selectedText === undefined ? '' : `${String.fromCharCode(65 + selected)}.`}</span><span className="answer-choice-text">{selected === undefined ? 'Not Answered' : selectedText === undefined ? 'Saved response unavailable' : <MathText text={selectedText}/>}</span></p>
            <p><strong>Correct answer:</strong><span className="answer-choice-code">{correctText === undefined || question.correctIndex === null ? '' : `${String.fromCharCode(65 + question.correctIndex)}.`}</span><span className="answer-choice-text">{correctText === undefined || question.correctIndex === null ? 'Not available' : <MathText text={correctText}/>}</span></p>
          </div>
          <QuestionReview question={question} answerVisible={false}/>
        </article>;
      })}</div>
    </section>
    <div className="bottom-actions"><Link className="button button-outline" to="/mocks">All mock tests</Link><Link className="button button-dark" to="/questions">Question bank</Link></div>
  </div>;
}
