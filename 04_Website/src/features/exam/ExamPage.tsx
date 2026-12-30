import { useEffect, useMemo, useRef, useState } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import { Flag, ChevronLeft, ChevronRight, Clock3 } from 'lucide-react';
import type { AppData, ExamAttempt, Question } from '../../types';
import { useUserState } from '../../contexts/UserStateContext';
import { formatDuration } from '../../utils/results';
import { EmptyState } from '../../components/Notice';
import { MathText } from '../../components/MathText';

export function ExamPage({ data }: { data: AppData }) {
  const { setId = '' } = useParams();
  const [query] = useSearchParams();
  const requestedAttemptId = query.get('attemptId');
  const navigate = useNavigate();
  const { attempts, startAttempt, saveAttempt, completeAttempt } = useUserState();
  const mock = data.mocks.find((item) => item.id === setId);
  const questionMap = useMemo(() => new Map(data.questions.map((question) => [question.id, question])), [data.questions]);
  const questions = useMemo(() => (mock?.questionIds ?? []).map((id) => questionMap.get(id)).filter((item): item is Question => item !== undefined), [mock, questionMap]);
  const [attempt, setAttempt] = useState<ExamAttempt | null>(null);
  const [now, setNow] = useState(Date.now());
  const [currentIndex, setCurrentIndex] = useState(0);
  const [navOpen, setNavOpen] = useState(false);
  const submitted = useRef(false);
  const started = useRef(false);

  useEffect(() => {
    if (!mock || started.current) return;
    const requested = requestedAttemptId ? attempts.find((item) => item.id === requestedAttemptId && item.mockId === mock.id) : undefined;
    const active = attempts.find((item) => item.mockId === mock.id && item.status === 'in-progress');
    const next = requested ?? active;
    if (next?.status === 'completed') {
      navigate(`/results/${next.id}`, { replace: true });
      started.current = true;
      return;
    }
    if (next) {
      setAttempt(next);
      if (!requestedAttemptId || next.id !== requestedAttemptId) navigate(`/exam/${mock.id}?attemptId=${encodeURIComponent(next.id)}`, { replace: true });
    } else {
      const created = startAttempt(mock.id, data.examConfig.durationMinutes);
      setAttempt(created);
      navigate(`/exam/${mock.id}?attemptId=${encodeURIComponent(created.id)}`, { replace: true });
    }
    started.current = true;
  }, [mock, requestedAttemptId, attempts, navigate, startAttempt, data.examConfig.durationMinutes]);

  const submit = (autoSubmitted = false) => {
    if (!attempt || submitted.current) return;
    submitted.current = true;
    const completed = completeAttempt(attempt, autoSubmitted);
    navigate(`/results/${completed.id}`, { replace: true });
  };

  useEffect(() => {
    if (!attempt || attempt.status !== 'in-progress') return;
    const update = () => {
      const timestamp = Date.now();
      setNow(timestamp);
      if (timestamp >= attempt.deadlineAt) submit(true);
    };
    update();
    const interval = window.setInterval(update, 1000);
    return () => window.clearInterval(interval);
  }, [attempt]);

  useEffect(() => {
    if (!attempt || attempt.status !== 'in-progress') return;
    const warn = (event: BeforeUnloadEvent) => { event.preventDefault(); event.returnValue = ''; };
    window.addEventListener('beforeunload', warn);
    return () => window.removeEventListener('beforeunload', warn);
  }, [attempt]);

  if (!mock) return <div className="exam-error"><EmptyState title="Examination not found"><Link to="/mocks">Return to mock examinations</Link></EmptyState></div>;
  if (!attempt || questions.length !== mock.questionCount) return <div className="exam-error"><EmptyState title="Preparing examination">Checking question data and restoring your saved attempt…</EmptyState></div>;
  const current = questions[currentIndex];
  const remaining = Math.max(0, Math.ceil((attempt.deadlineAt - now) / 1000));
  const answeredCount = Object.keys(attempt.answers).length;
  const reviewCount = attempt.reviewIds.length;
  const setAnswer = (optionIndex: number) => {
    const next = { ...attempt, answers: { ...attempt.answers, [current.id]: optionIndex } };
    setAttempt(next); saveAttempt(next);
  };
  const toggleReview = () => {
    const reviewIds = attempt.reviewIds.includes(current.id) ? attempt.reviewIds.filter((id) => id !== current.id) : [...attempt.reviewIds, current.id];
    const next = { ...attempt, reviewIds };
    setAttempt(next); saveAttempt(next);
  };
  const clearAnswer = () => {
    const answers = { ...attempt.answers };
    delete answers[current.id];
    const next = { ...attempt, answers };
    setAttempt(next); saveAttempt(next);
  };
  const confirmSubmit = () => {
    const missing = questions.length - answeredCount;
    const message = missing > 0 ? `You have ${missing} unanswered question(s). Submit this examination?` : 'Submit this examination and calculate your score?';
    if (window.confirm(message)) submit(false);
  };
  const jump = (index: number) => { setCurrentIndex(index); setNavOpen(false); window.scrollTo({ top: 0, behavior: 'auto' }); };
  return <div className="exam-screen">
    <header className="exam-topbar">
      <Link to="/mocks" className="exam-wordmark" title="Pause and return to mocks">AGeE <span>·</span> {mock.name}</Link>
      <div className={`exam-timer ${remaining < 300 ? 'timer-low' : ''}`} aria-live="polite"><Clock3 size={17} /><span>{formatDuration(remaining)}</span><small>{data.examConfig.durationProvisional ? 'provisional duration' : 'remaining'}</small></div>
      <button className="button button-dark submit-top" type="button" onClick={confirmSubmit}>Submit examination</button>
    </header>
    <div className="exam-meta-bar"><span>{answeredCount} answered</span><span>{questions.length - answeredCount} unanswered</span><span>{reviewCount} for review</span><span>Saved locally on this device</span></div>
    <div className="exam-layout">
      <section className="exam-question-panel" aria-labelledby="exam-question-heading">
        <div className="exam-progress-line"><span>Question {String(currentIndex + 1).padStart(2, '0')} of {questions.length}</span><div className="progress-track"><span style={{ width: `${((currentIndex + 1) / questions.length) * 100}%` }} /></div><span className="mono-tag">{current.id}</span></div>
        <p className="exam-topic">{current.officialCode} · Chapter {current.chapterNumber} / {current.subtopicNumber}</p>
        <h1 id="exam-question-heading" className="exam-question-stem"><MathText text={current.question}/></h1>
        <fieldset className="exam-options">
          <legend className="sr-only">Choose one answer</legend>
          {current.options.map((option, index) => <label key={`${current.id}-${index}`} className={`exam-option ${attempt.answers[current.id] === index ? 'exam-option-selected' : ''}`}>
            <input type="radio" name={`answer-${current.id}`} value={index} checked={attempt.answers[current.id] === index} onChange={() => setAnswer(index)} />
            <span className="option-letter">{String.fromCharCode(65 + index)}.</span><span className="option-text"><MathText text={option}/></span>
          </label>)}
        </fieldset>
        <div className="exam-question-actions"><button type="button" className={`button button-outline ${attempt.reviewIds.includes(current.id) ? 'button-marked' : ''}`} onClick={toggleReview}><Flag size={15} />{attempt.reviewIds.includes(current.id) ? 'Remove review mark' : 'Mark for review'}</button>{attempt.answers[current.id] !== undefined && <button type="button" className="text-button" onClick={clearAnswer}>Clear response</button>}</div>
        <div className="exam-navigation"><button type="button" className="button button-outline" disabled={currentIndex === 0} onClick={() => jump(currentIndex - 1)}><ChevronLeft size={16} /> Previous</button><button type="button" className="button button-dark" disabled={currentIndex === questions.length - 1} onClick={() => jump(currentIndex + 1)}>Next <ChevronRight size={16} /></button></div>
        <div className="exam-submit-mobile"><button type="button" className="button button-dark" onClick={confirmSubmit}>Submit examination</button></div>
      </section>
      <aside className="question-navigator">
        <div className="navigator-heading"><h2>Question navigator</h2><span className="mono-tag">{answeredCount}/{questions.length}</span><button className="navigator-toggle" type="button" onClick={() => setNavOpen((value) => !value)} aria-expanded={navOpen}>{navOpen ? 'Hide' : 'Show'}</button></div>
        <div className={`navigator-content ${navOpen ? 'navigator-content-open' : ''}`}>
        <div className="navigator-legend"><span><i className="legend-current" />Current</span><span><i className="legend-answered" />Answered</span><span><i className="legend-review" />Review</span></div>
        <div className="navigator-grid" role="navigation" aria-label="Jump to question">
          {questions.map((question, index) => {
            const answered = attempt.answers[question.id] !== undefined;
            const marked = attempt.reviewIds.includes(question.id);
            return <button key={question.id} type="button" className={`navigator-number ${index === currentIndex ? 'current' : ''} ${answered ? 'answered' : ''} ${marked ? 'review' : ''}`} onClick={() => jump(index)} aria-label={`Question ${index + 1}${answered ? ', answered' : ', unanswered'}${marked ? ', marked for review' : ''}`} aria-current={index === currentIndex ? 'step' : undefined}>{index + 1}</button>;
          })}
        </div>
        <div className="navigator-bottom"><span>{questions.length - answeredCount} not answered</span><span>{reviewCount} marked</span></div>
        <button className="text-button navigator-submit" type="button" onClick={confirmSubmit}>Review and submit <span aria-hidden="true">↗</span></button>
        </div>
      </aside>
    </div>
    {remaining < 300 && remaining > 0 && <div className="time-alert" role="status">Five minutes or less remain. Your responses continue to save automatically.</div>}
    {data.examConfig.durationProvisional && <div className="exam-provisional-note">Duration is a provisional study setting; confirm the current NEC session notice.</div>}
  </div>;
}
