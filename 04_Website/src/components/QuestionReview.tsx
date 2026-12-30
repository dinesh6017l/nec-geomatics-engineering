import type { Question } from '../types';
import { MathExpression } from './MathExpression';
import { MathText } from './MathText';

export function QuestionReview({ question, answerVisible = true }: { question: Question; answerVisible?: boolean }) {
  const explanation = question.technicalExplanation || question.simpleExplanation || question.sourceExplanation;
  const tip = question.examTip && !/original answer key|consult the cited syllabus|not supplied|not applicable/i.test(question.examTip) ? question.examTip : '';
  // Only independently checked expressions are presented as equations. Other
  // inherited formula strings remain in the internal review queue until checked.
  const formula = question.id === 'SRC01700' ? question.formula : '';
  return <div className="answer-notes">
    {answerVisible && question.answerAvailable && <section className="answer-section"><h3>Correct answer</h3><p><strong>{String.fromCharCode(65 + (question.correctIndex ?? 0))}.</strong> {question.correctAnswer ?? question.options[question.correctIndex ?? 0]}</p></section>}
    {explanation && <section className="answer-section"><h3>Explanation</h3><p><MathText text={explanation}/></p></section>}
    {formula && <section className="answer-section"><h3>Calculation / Formula</h3><div className="question-formula"><MathExpression latex={formula} display label="Question calculation formula"/></div></section>}
    {tip && <section className="answer-section"><h3>Exam tip</h3><p>{tip}</p></section>}
  </div>;
}
