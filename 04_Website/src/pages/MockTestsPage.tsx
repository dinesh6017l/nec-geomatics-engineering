import { Link, useNavigate } from 'react-router-dom';
import type { AppData } from '../types';
import { useUserState } from '../contexts/UserStateContext';
import { calculateResults } from '../utils/results';
import { PageHeading } from '../components/PageHeading';
import { Notice } from '../components/Notice';

export function MockTestsPage({ data }: { data: AppData }) {
  const { attempts, startAttempt } = useUserState();
  const navigate = useNavigate();
  const begin = (mockId: string) => {
    const active = attempts.find((attempt) => attempt.mockId === mockId && attempt.status === 'in-progress');
    const attempt = active ?? startAttempt(mockId, data.examConfig.durationMinutes);
    navigate(`/exam/${mockId}?attemptId=${encodeURIComponent(attempt.id)}`);
  };
  return <div className="content-wrap">
    <PageHeading eyebrow="Assessment" title="Mock examinations" description="Three independently composed, 100-question papers. Each follows the project’s documented 10-per-chapter working pattern and represents all 60 official syllabus subtopics." />
    <Notice tone="warning"><strong>Pattern note.</strong> The 100 × 1 mark format appears in NEC model papers. The 10-per-chapter allocation is documented as reported revised guidance, not independently confirmed in a newer official NEC notice. Examination duration is provisional; verify the notice for your session.</Notice>
    <div className="mock-list">
      {data.mocks.map((mock, index) => {
        const active = attempts.find((attempt) => attempt.mockId === mock.id && attempt.status === 'in-progress');
        const previous = attempts.find((attempt) => attempt.mockId === mock.id && attempt.status === 'completed');
        const results = previous ? calculateResults(previous, mock.questionIds.map((id) => data.questions.find((question) => question.id === id)).filter((question) => question !== undefined)) : null;
        return <article className="mock-row" key={mock.id}>
          <span className="mock-index">{String(index + 1).padStart(2, '0')}</span>
          <div className="mock-description"><h2>{mock.name}</h2><p>{mock.questionCount} questions · {mock.totalMarks} marks · {data.examConfig.durationMinutes} min{data.examConfig.durationProvisional ? ' provisional' : ''}</p><small>10 per chapter · all 60 subtopics · {mock.numericalCount} numerical / formula-based items</small></div>
          <div className="mock-status">{active ? <span className="status-label status-active">In progress</span> : previous && results ? <span className="status-label">Latest score {results.score}/{results.total}</span> : <span className="status-label">Not attempted</span>}{previous && <Link className="subtle-link" to={`/results/${previous.id}`}>Review latest</Link>}</div>
          <button type="button" className="button button-dark mock-action" onClick={() => begin(mock.id)}>{active ? 'Resume' : previous ? 'Retake' : 'Start'} <span aria-hidden="true">↗</span></button>
        </article>;
      })}
    </div>
    <section className="method-note section-block"><p className="eyebrow">How the papers were assembled</p><p>Each paper has ten questions from every chapter and at least one from each chapter’s six subtopics. The remaining chapter slots rotate among subtopics using syllabus breadth, technical depth, computational relevance, NEC-sample representation, and inverse source-bank coverage. The detailed allocation and checks are in the workbook’s <Link to="/about">project notes</Link>.</p></section>
  </div>;
}
