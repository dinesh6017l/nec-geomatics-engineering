import { useMemo, useState } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import type { AppData, Question, QuestionType, Difficulty } from '../../types';
import { useUserState } from '../../contexts/UserStateContext';
import { getIncorrectQuestionIds } from '../../utils/results';
import { PageHeading } from '../../components/PageHeading';
import { Notice, EmptyState } from '../../components/Notice';
import { QuestionCard } from './QuestionCard';

const questionTypes: QuestionType[] = ['Conceptual','Definition','Technical principle','Instrumentation','Surveying procedure','Formula-based','Numerical calculation','Standards and specifications','Technical comparison','Application of technical knowledge'];
const difficulties: Difficulty[] = ['Easy','Moderate','Difficult','Advanced'];
const PAGE_SIZE = 20;

export function QuestionBankPage({ data }: { data: AppData }) {
  const [params, setParams] = useSearchParams();
  const navigate = useNavigate();
  const { attempts, bookmarks, difficultQuestionIds, practiceAnswers, setPracticeQueue } = useUserState();
  const [search, setSearch] = useState(params.get('q') ?? '');
  const [page, setPage] = useState(1);
  const chapterFilter = params.get('chapter') ?? '';
  const subtopicFilter = params.get('subtopic') ?? '';
  const mappingFilter = params.get('mapping') ?? '';
  const [difficulty, setDifficulty] = useState('');
  const [type, setType] = useState('');
  const [source, setSource] = useState('');
  const [mode, setMode] = useState(params.get('filter') ?? 'all');
  const answered = useMemo(() => new Set([...attempts.flatMap((attempt) => Object.keys(attempt.answers)), ...Object.keys(practiceAnswers)]), [attempts, practiceAnswers]);
  const incorrect = useMemo(() => new Set([...getIncorrectQuestionIds(attempts, data.questions), ...data.questions.filter((question) => practiceAnswers[question.id] !== undefined && practiceAnswers[question.id] !== question.correctIndex).map((question) => question.id)]), [attempts, data.questions, practiceAnswers]);
  const sources = [...new Set(data.questions.map((question) => question.source).filter(Boolean))].sort();
  const subtopics = data.syllabus.find((chapter) => String(chapter.number) === chapterFilter)?.subtopics ?? data.syllabus.flatMap((chapter) => chapter.subtopics);
  const filtered = useMemo(() => {
    const term = search.trim().toLowerCase();
    return data.questions.filter((question) => {
      if (chapterFilter && String(question.chapterNumber) !== chapterFilter) return false;
      if (subtopicFilter && question.subtopicNumber !== subtopicFilter) return false;
      if (difficulty && question.difficulty !== difficulty) return false;
      if (type && question.questionType !== type) return false;
      if (source && question.source !== source) return false;
      if (mappingFilter && question.mappingStatus !== mappingFilter) return false;
      if (mode === 'numerical' && !question.isNumerical) return false;
      if (mode === 'theoretical' && question.isNumerical) return false;
      if (mode === 'answered' && !answered.has(question.id)) return false;
      if (mode === 'unanswered' && answered.has(question.id)) return false;
      if (mode === 'incorrect' && !incorrect.has(question.id)) return false;
      if (mode === 'bookmarked' && !bookmarks.includes(question.id)) return false;
      if (mode === 'difficult' && !difficultQuestionIds.includes(question.id)) return false;
      if (!term) return true;
      const haystack = [question.id,question.question,...question.options,question.chapterTitle,question.subtopicTitle,question.officialCode,question.sourceLabel].join(' ').toLowerCase();
      return haystack.includes(term);
    });
  }, [data.questions, chapterFilter, subtopicFilter, mappingFilter, difficulty, type, source, mode, answered, incorrect, bookmarks, difficultQuestionIds, search]);
  const totalPages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const visible = filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);
  const updateQuery = (key: string, value: string) => {
    const next = new URLSearchParams(params);
    if (value) next.set(key, value); else next.delete(key);
    setParams(next, { replace: true }); setPage(1);
  };
  const startFilteredPractice = () => {
    const eligible = filtered.filter((question) => question.answerAvailable && question.options.length === 4 && question.mappingStatus === 'mapped').map((question) => question.id);
    if (!eligible.length) return;
    setPracticeQueue(eligible); navigate('/practice');
  };
  return <div className="content-wrap">
    <PageHeading eyebrow="Reference library" title="Question bank" description="Search the collected bank and clearly labeled syllabus-derived questions. Answers stay hidden until you open an individual question." action={<button className="button button-dark" type="button" onClick={startFilteredPractice} disabled={!filtered.some((question) => question.answerAvailable && question.options.length === 4 && question.mappingStatus === 'mapped')}>Practice filtered ({filtered.filter((question) => question.answerAvailable && question.options.length === 4 && question.mappingStatus === 'mapped').length})</button>} />
    <Notice>Unclassified records and invalid source items remain searchable for review but are excluded from generated mock papers. Filter by “Needs review” is not a classification: use the “Unclassified” mapping filter below.</Notice>
    <section className="filter-panel" aria-label="Question filters">
      <label className="filter-search">Search question bank<input type="search" value={search} onChange={(event) => { setSearch(event.target.value); setPage(1); }} placeholder="Question, option, ID, or technical term" /></label>
      <label>Chapter<select value={chapterFilter} onChange={(event) => { const next = new URLSearchParams(params); if (event.target.value) next.set('chapter',event.target.value); else next.delete('chapter'); next.delete('subtopic'); setParams(next,{replace:true}); setPage(1); }}><option value="">All chapters</option>{data.syllabus.map((chapter) => <option value={chapter.number} key={chapter.number}>{chapter.number}. {chapter.title}</option>)}</select></label>
      <label>Subtopic<select value={subtopicFilter} onChange={(event) => updateQuery('subtopic',event.target.value)}><option value="">All subtopics</option>{subtopics.map((subtopic) => <option value={subtopic.number} key={subtopic.number}>{subtopic.number} · {subtopic.title}</option>)}</select></label>
      <label>Difficulty<select value={difficulty} onChange={(event) => { setDifficulty(event.target.value); setPage(1); }}><option value="">All levels</option>{difficulties.map((level) => <option key={level}>{level}</option>)}</select></label>
      <label>Question type<select value={type} onChange={(event) => { setType(event.target.value); setPage(1); }}><option value="">All types</option>{questionTypes.map((item) => <option key={item}>{item}</option>)}</select></label>
      <label>Source<select value={source} onChange={(event) => { setSource(event.target.value); setPage(1); }}><option value="">All sources</option>{sources.map((item) => <option key={item}>{item}</option>)}</select></label>
      <label>Classification<select value={params.get('mapping') ?? ''} onChange={(event) => updateQuery('mapping',event.target.value)}><option value="">All</option><option value="mapped">Mapped</option><option value="needs-review">Unclassified / review</option></select></label>
      <label>Practice status<select value={mode} onChange={(event) => { setMode(event.target.value); updateQuery('filter',event.target.value === 'all' ? '' : event.target.value); }}><option value="all">All questions</option><option value="numerical">Numerical / formula</option><option value="theoretical">Theoretical</option><option value="answered">Answered before</option><option value="unanswered">Not answered</option><option value="incorrect">Answered incorrectly</option><option value="bookmarked">Bookmarked</option><option value="difficult">Marked difficult</option></select></label>
    </section>
    <div className="results-toolbar"><span><strong>{filtered.length.toLocaleString()}</strong> matching records</span><button type="button" className="text-button" onClick={() => { setSearch(''); setDifficulty(''); setType(''); setSource(''); setMode('all'); setParams(new URLSearchParams()); setPage(1); }}>Reset filters</button></div>
    {visible.length ? <div className="question-results">{visible.map((question: Question) => <QuestionCard key={question.id} question={question} compact />)}</div> : <EmptyState title="No questions match those filters">Try a broader term or reset one of the selected filters.</EmptyState>}
    {totalPages > 1 && <nav className="pagination" aria-label="Question result pages"><button className="button button-outline" disabled={page <= 1} onClick={() => setPage((value) => value - 1)} type="button">Previous</button><span>Page {page} of {totalPages}</span><button className="button button-outline" disabled={page >= totalPages} onClick={() => setPage((value) => value + 1)} type="button">Next</button></nav>}
  </div>;
}
