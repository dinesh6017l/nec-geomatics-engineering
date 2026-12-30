import { Link } from 'react-router-dom';
import type { AppData } from '../types';
import { useUserState } from '../contexts/UserStateContext';

export function HomePage({ data }: { data: AppData }) {
  const { attempts, lastVisitedSubtopic } = useUserState();
  const active = attempts.find((attempt) => attempt.status === 'in-progress');
  const latest = attempts[0];
  const resumeHref = active ? `/exam/${active.mockId}?attemptId=${encodeURIComponent(active.id)}` : latest?.status === 'completed' ? `/results/${latest.id}` : '/mocks';
  const resumeTitle = active ? 'Resume unfinished examination' : latest?.status === 'completed' ? 'Review your latest result' : 'Begin an examination';
  const mappedCount = data.questions.filter((question) => question.mappingStatus === 'mapped').length;
  return <div className="content-wrap">
    <section className="home-hero">
      <p className="eyebrow">Independent study resource · Geomatics Engineering</p>
      <h1>Geomatics<br /><em>Engineering.</em></h1>
      <p className="hero-lede">A focused environment for technical learning and NEC examination preparation.</p>
      <div className="hero-actions"><Link className="button button-dark" to={active ? `/exam/${active.mockId}?attemptId=${encodeURIComponent(active.id)}` : '/mocks'}>{active ? 'Resume examination' : 'Begin examination'}</Link><Link className="button button-outline" to="/syllabus">Explore syllabus</Link></div>
      <p className="hero-caution">Syllabus-aligned practice. Not an official NEC website.</p>
    </section>

    <section className="overview-strip" aria-label="Study overview">
      <div><strong>{data.meta.questionCount.toLocaleString()}</strong><span>source and generated records</span></div>
      <div><strong>{mappedCount.toLocaleString()}</strong><span>rule-mapped questions</span></div>
      <div><strong>{data.meta.chapterCount}</strong><span>official chapters</span></div>
      <div><strong>{data.mocks.length}</strong><span>full-length mock tests</span></div>
    </section>

    <section className="section-block continue-block">
      <div className="section-heading"><div><p className="eyebrow">Your workspace</p><h2>Continue studying</h2></div></div>
      <div className="continue-row">
        <div><strong>{resumeTitle}</strong><p>{active ? 'Your saved answers and timer remain available on this device.' : latest ? `Most recent activity: ${new Date(latest.startedAt).toLocaleString()}.` : 'Start a mock or explore a chapter. Progress stays in this browser.'}</p></div>
        <Link className="arrow-link" to={resumeHref}>Open <span aria-hidden="true">↗</span></Link>
      </div>
      {lastVisitedSubtopic && <div className="continue-row compact-row"><div><strong>Last syllabus topic</strong><p>{lastVisitedSubtopic}</p></div><Link className="arrow-link" to={`/questions?subtopic=${encodeURIComponent(lastVisitedSubtopic)}`}>Return <span aria-hidden="true">↗</span></Link></div>}
    </section>

    <section className="section-block">
      <div className="section-heading"><div><p className="eyebrow">Official syllabus structure</p><h2>Ten chapters</h2></div><Link className="arrow-link" to="/syllabus">Open syllabus <span aria-hidden="true">↗</span></Link></div>
      <ol className="chapter-index">
        {data.syllabus.map((chapter) => {
          const count = data.questions.filter((question) => question.chapterNumber === chapter.number).length;
          return <li key={chapter.number}>
            <span className="chapter-number">{String(chapter.number).padStart(2, '0')}</span>
            <Link to={`/questions?chapter=${chapter.number}`} className="chapter-name"><strong>{chapter.title}</strong><small>{chapter.code} · {chapter.subtopics.length} subtopics</small></Link>
            <span className="chapter-count">{count.toLocaleString()} questions</span>
            <span className="chapter-arrow" aria-hidden="true">↗</span>
          </li>;
        })}
      </ol>
    </section>

    <section className="section-block home-tools">
      <div className="section-heading"><div><p className="eyebrow">Study tools</p><h2>Choose a direction</h2></div></div>
      <div className="tool-links">
        <Link to="/questions"><span>01</span><strong>Search the question bank</strong><small>Filter by chapter, type, source, and difficulty.</small></Link>
        <Link to="/revision"><span>02</span><strong>Review technical notes</strong><small>Definitions, equations, comparisons, and exam tips.</small></Link>
        <Link to="/progress"><span>03</span><strong>Check your progress</strong><small>Local attempt history and chapter performance.</small></Link>
      </div>
    </section>
  </div>;
}
