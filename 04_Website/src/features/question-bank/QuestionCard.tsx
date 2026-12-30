import { useState } from 'react';
import { Bookmark, BookmarkCheck, Flag, Info } from 'lucide-react';
import { useUserState } from '../../contexts/UserStateContext';
import { QuestionReview } from '../../components/QuestionReview';
import { MathText } from '../../components/MathText';
import type { Question } from '../../types';

export function QuestionCard({ question, compact = false, forceExplanation }: { question: Question; compact?: boolean; forceExplanation?: boolean }) {
  const { bookmarks, difficultQuestionIds, toggleBookmark, toggleDifficult } = useUserState();
  const [revealed, setRevealed] = useState(false);
  const show = forceExplanation ?? revealed;
  const bookmarked = bookmarks.includes(question.id);
  const difficult = difficultQuestionIds.includes(question.id);
  return (
    <article className={`question-card ${compact ? 'question-card-compact' : ''}`} id={`q-${question.id}`}>
      <div className="question-card-top">
        <div className="question-tags">
          <span className="mono-tag">{question.id}</span>
          {question.officialCode && <span className="mono-tag quiet-tag">{question.officialCode}</span>}
          <span className="text-tag">{question.difficulty}</span>
          <span className="text-tag">{question.questionType}</span>
          {question.generated && <span className="text-tag generated-tag">Syllabus-derived</span>}
          {!question.answerAvailable && <span className="text-tag warning-tag">Answer review</span>}
        </div>
        <div className="icon-actions">
          <button type="button" className={`icon-button ${bookmarked ? 'selected' : ''}`} onClick={() => toggleBookmark(question.id)} aria-label={bookmarked ? 'Remove bookmark' : 'Bookmark question'} title={bookmarked ? 'Remove bookmark' : 'Bookmark question'}>
            {bookmarked ? <BookmarkCheck size={17} /> : <Bookmark size={17} />}
          </button>
          <button type="button" className={`icon-button ${difficult ? 'selected' : ''}`} onClick={() => toggleDifficult(question.id)} aria-label={difficult ? 'Remove difficult marker' : 'Mark as difficult'} title={difficult ? 'Remove difficult marker' : 'Mark as difficult'}>
            <Flag size={17} />
          </button>
        </div>
      </div>
      <p className="question-location">{question.chapterNumber ? `Chapter ${question.chapterNumber} · ${question.chapterTitle}` : 'Unclassified / expert review'}{question.subtopicNumber ? ` · ${question.subtopicNumber} ${question.subtopicTitle}` : ''}</p>
      <h2 className="question-stem"><MathText text={question.question || 'Question text was not recoverable.'} /></h2>
      <ol className="option-list" type="A">
        {question.options.map((option, index) => {
          const correct = show && question.answerAvailable && index === question.correctIndex;
          return <li key={`${question.id}-${index}`} className={correct ? 'correct-option' : ''}><span className="option-letter">{String.fromCharCode(65 + index)}.</span><span className="option-text"><MathText text={option} /></span></li>;
        })}
      </ol>
      {!forceExplanation && <button className="text-button reveal-button" type="button" onClick={() => setRevealed((value) => !value)}>
        <Info size={15} /> {revealed ? 'Hide answer' : 'Show answer'}
      </button>}
      {show && <QuestionReview question={question} />}
      {!compact && <div className="question-source">{question.sourceLabel}{question.recovered ? ' · recovered from a single-cell import' : ''}</div>}
    </article>
  );
}
