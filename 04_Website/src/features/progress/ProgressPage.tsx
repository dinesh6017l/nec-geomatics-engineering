import { Link } from 'react-router-dom';
import type { AppData } from '../../types';
import { useUserState } from '../../contexts/UserStateContext';
import { calculateResults } from '../../utils/results';
import { PageHeading } from '../../components/PageHeading';
import { EmptyState, Notice } from '../../components/Notice';

export function ProgressPage({ data }: { data: AppData }) {
  const { attempts, bookmarks, difficultQuestionIds, lastVisitedSubtopic, clearLocalProgress } = useUserState();
  const completed = attempts.filter((attempt) => attempt.status === 'completed');
  const results = completed.map((attempt) => {
    const mock = data.mocks.find((item) => item.id === attempt.mockId);
    const questions = (mock?.questionIds ?? []).map((id) => data.questions.find((item) => item.id === id)).filter((item) => item !== undefined);
    return { attempt, result: calculateResults(attempt, questions), mockName: mock?.name ?? attempt.mockId };
  });
  const avg = results.length ? Math.round(results.reduce((sum, item) => sum + item.result.accuracy, 0) / results.length) : 0;
  const chapterRows = data.syllabus.map((chapter) => {
    const rows = results.flatMap((item) => item.result.chapterStats.filter((stat) => stat.chapterNumber === chapter.number));
    const total = rows.reduce((sum, row) => sum + row.total, 0); const correct = rows.reduce((sum, row) => sum + row.correct, 0);
    return { chapter, total, correct, accuracy: total ? Math.round(correct / total * 100) : null };
  });
  const reset = () => { if (window.confirm('Clear saved attempts, bookmarks, difficult markers, and revision status from this browser? This cannot be undone.')) clearLocalProgress(); };
  return <div className="content-wrap">
    <PageHeading eyebrow="Local study record" title="Study progress" description="Your attempts and study markers remain in this browser. No account or remote tracking is used." action={<Link className="button button-outline" to="/bookmarks">Saved questions ↗</Link>} />
    <div className="overview-strip progress-overview"><div><strong>{completed.length}</strong><span>completed examinations</span></div><div><strong>{avg}%</strong><span>average accuracy</span></div><div><strong>{bookmarks.length}</strong><span>bookmarks</span></div><div><strong>{difficultQuestionIds.length}</strong><span>marked difficult</span></div></div>
    {lastVisitedSubtopic && <Notice><strong>Continue from:</strong> {lastVisitedSubtopic} · <Link to={`/questions?subtopic=${encodeURIComponent(lastVisitedSubtopic)}`}>Open topic questions</Link></Notice>}
    <section className="section-block"><div className="section-heading"><div><p className="eyebrow">Performance by chapter</p><h2>Chapter record</h2></div></div><div className="performance-table-wrap"><table className="data-table"><thead><tr><th>Chapter</th><th>Correct</th><th>Answered items</th><th>Accuracy</th></tr></thead><tbody>{chapterRows.map(({ chapter, total, correct, accuracy }) => <tr key={chapter.number}><td><span className="mono-tag">{String(chapter.number).padStart(2,'0')}</span> {chapter.title}</td><td>{total ? correct : '—'}</td><td>{total || '—'}</td><td>{accuracy === null ? 'Not attempted' : <><span className="accuracy-track"><i style={{ width: `${accuracy}%` }} /></span>{accuracy}%</>}</td></tr>)}</tbody></table></div></section>
    <section className="section-block"><div className="section-heading"><div><p className="eyebrow">History</p><h2>Examination attempts</h2></div><Link className="arrow-link" to="/mocks">Open mock tests ↗</Link></div>
      {!attempts.length ? <EmptyState title="No attempts yet">Your first examination will appear here after you begin.</EmptyState> : <div className="attempt-list">{attempts.map((attempt) => {
        const item = results.find((result) => result.attempt.id === attempt.id);
        return <div className="attempt-row" key={attempt.id}><div><strong>{item?.mockName ?? attempt.mockId}</strong><p>{new Date(attempt.startedAt).toLocaleString()} · {attempt.status === 'completed' ? `${item?.result.score ?? 0}/${item?.result.total ?? 0} · ${item?.result.accuracy ?? 0}%` : 'In progress'}</p></div><Link className="arrow-link" to={attempt.status === 'completed' ? `/results/${attempt.id}` : `/exam/${attempt.mockId}?attemptId=${encodeURIComponent(attempt.id)}`}>{attempt.status === 'completed' ? 'Review result ↗' : 'Resume ↗'}</Link></div>;
      })}</div>}
    </section>
    <section className="section-block privacy-block"><div><p className="eyebrow">This device only</p><h2>Local progress storage</h2><p>Attempts, bookmarks, revision checks, and difficult-question markers use browser LocalStorage. Clearing browser data removes them. Exporting progress is not currently supported.</p></div><button className="button button-outline danger-outline" type="button" onClick={reset}>Clear local progress</button></section>
  </div>;
}
