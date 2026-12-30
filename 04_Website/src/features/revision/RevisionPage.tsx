import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { Printer } from 'lucide-react';
import type { AppData } from '../../types';
import { useUserState } from '../../contexts/UserStateContext';
import { PageHeading } from '../../components/PageHeading';
import { EmptyState } from '../../components/Notice';

export function RevisionPage({ data }: { data: AppData }) {
  const [query, setQuery] = useState('');
  const [area, setArea] = useState('');
  const { revisionDone, toggleRevisionDone } = useUserState();
  const areas = [...new Set(data.revision.map((note) => note.area))].sort();
  const notes = useMemo(() => data.revision.filter((note) => {
    if (area && note.area !== area) return false;
    const term = query.trim().toLowerCase();
    return !term || [note.area,note.concept,note.rule,note.memoryTrick,note.examTip].join(' ').toLowerCase().includes(term);
  }), [data.revision, area, query]);
  return <div className="content-wrap">
    <PageHeading eyebrow="Technical reference" title="Revision library" description="Concise rules, formulas, definitions, and memory cues derived from the source explanations and generated syllabus items." action={<button className="button button-outline" type="button" onClick={() => window.print()}><Printer size={16} /> Print notes</button>} />
    <div className="revision-toolbar"><label>Search revision notes<input type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Formula, concept, or term" /></label><label>Area<select value={area} onChange={(event) => setArea(event.target.value)}><option value="">All areas</option>{areas.map((item) => <option key={item}>{item}</option>)}</select></label><span>{notes.length} notes</span></div>
    {!notes.length ? <EmptyState title="No revision notes found">Try a broader keyword or another area.</EmptyState> : <div className="revision-list">{notes.map((note, index) => {
      const id = `${note.area}-${note.concept}-${index}`;
      const matchingChapter = data.syllabus.find((chapter) => chapter.title === note.area);
      return <article className={`revision-note ${revisionDone.includes(id) ? 'revision-complete' : ''}`} key={id}>
        <div className="revision-note-top"><span className="eyebrow">{note.area}</span><button type="button" className="text-button" onClick={() => toggleRevisionDone(id)}>{revisionDone.includes(id) ? 'Reviewed ✓' : 'Mark reviewed'}</button></div>
        <h2>{note.concept}</h2><p className="revision-rule">{note.rule}</p>
        {note.memoryTrick && <p><strong>Memory:</strong> {note.memoryTrick}</p>}
        {note.examTip && <p><strong>Exam tip:</strong> {note.examTip}</p>}
        <div className="revision-note-bottom"><span>{note.source}</span>{matchingChapter && <Link to={`/questions?chapter=${matchingChapter.number}`}>Related questions ↗</Link>}</div>
      </article>;
    })}</div>}
  </div>;
}
