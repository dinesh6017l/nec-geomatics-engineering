import { Link } from 'react-router-dom';
import type { AppData } from '../../types';
import { useUserState } from '../../contexts/UserStateContext';
import { PageHeading } from '../../components/PageHeading';

export function SyllabusPage({ data }: { data: AppData }) {
  const { attempts, setLastVisitedSubtopic } = useUserState();
  const attemptedIds = new Set(attempts.flatMap((attempt) => Object.keys(attempt.answers)));
  return <div className="content-wrap">
    <PageHeading eyebrow="Primary classification authority" title="Syllabus explorer" description="The chapter and subtopic names below follow the supplied NEC Geomatics Engineering syllabus PDF. Expand a chapter to inspect its official scope and open related questions." />
    <div className="syllabus-summary"><span>{data.syllabus.length} chapters</span><span>{data.syllabus.reduce((sum, chapter) => sum + chapter.subtopics.length, 0)} coded subtopics</span><span>{data.questions.filter((question) => question.mappingStatus === 'mapped').length.toLocaleString()} mapped questions</span></div>
    <div className="syllabus-chapters">
      {data.syllabus.map((chapter) => {
        const count = data.questions.filter((question) => question.chapterNumber === chapter.number).length;
        return <details className="syllabus-chapter" key={chapter.number} open={chapter.number === 1}>
          <summary><span className="chapter-number">{String(chapter.number).padStart(2, '0')}</span><span className="syllabus-summary-copy"><strong>{chapter.title}</strong><small>{chapter.code} · {chapter.subtopics.length} subtopics · {count} questions</small></span><span className="details-mark" aria-hidden="true">+</span></summary>
          <ol className="syllabus-subtopics">
            {chapter.subtopics.map((subtopic) => {
              const qs = data.questions.filter((question) => question.subtopicNumber === subtopic.number);
              const answered = qs.filter((question) => attemptedIds.has(question.id)).length;
              return <li key={subtopic.code}>
                <div className="subtopic-index"><span className="mono-tag">{subtopic.number}</span><span className="mono-tag quiet-tag">{subtopic.code}</span></div>
                <div className="subtopic-copy"><h3>{subtopic.title}</h3>{subtopic.description && <p>{subtopic.description}</p>}<small>{subtopic.collectedCount} collected · {subtopic.generatedCount} syllabus-derived</small></div>
                <div className="subtopic-progress"><span>{answered}/{qs.length} tried</span><Link to={`/questions?chapter=${chapter.number}&subtopic=${encodeURIComponent(subtopic.number)}`} onClick={() => setLastVisitedSubtopic(subtopic.number)}>Questions ↗</Link></div>
              </li>;
            })}
          </ol>
        </details>;
      })}
    </div>
    <p className="footnote">A question count indicates a rule-based syllabus assignment, not a claim that every examinable detail is covered. Unclassified source records remain accessible through the question bank’s mapping filter.</p>
  </div>;
}
