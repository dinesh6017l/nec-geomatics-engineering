import { BrowserRouter, Link, Route, Routes, useLocation } from 'react-router-dom';
import { AppDataProvider, useAppData } from './contexts/AppDataContext';
import { UserStateProvider, useUserState } from './contexts/UserStateContext';
import { Header } from './layouts/Header';
import { Footer } from './layouts/Footer';
import { HomePage } from './pages/HomePage';
import { MockTestsPage } from './pages/MockTestsPage';
import { ExamPage } from './features/exam/ExamPage';
import { ResultsPage } from './features/exam/ResultsPage';
import { QuestionBankPage } from './features/question-bank/QuestionBankPage';
import { PracticePage } from './features/question-bank/PracticePage';
import { SyllabusPage } from './features/syllabus/SyllabusPage';
import { RevisionPage } from './features/revision/RevisionPage';
import { BookmarksPage } from './features/progress/BookmarksPage';
import { ProgressPage } from './features/progress/ProgressPage';
import { AboutPage } from './pages/AboutPage';
import { LearningLibraryPage } from './features/learning/LearningLibraryPage';
import { EmptyState } from './components/Notice';
import './styles.css';

function DataGate() {
  const { data, loading, error, retry } = useAppData();
  const user = useUserState();
  const location = useLocation();
  const examinationScreen = location.pathname.startsWith('/exam/');
  if (loading) return <main className="loading-screen"><span className="loading-rule" /><p>Loading the validated question bank…</p></main>;
  if (error || !data) return <main className="site-main"><section className="empty-state"><h2>Study data is unavailable</h2><p>{error ?? 'Please retry loading local question data.'}</p><button className="button button-dark" type="button" onClick={retry}>Retry data load</button></section></main>;
  return <>
    {!examinationScreen && <Header />}
    {user.storageWarning && <div className="storage-warning"><span>{user.storageWarning}</span><button type="button" onClick={() => { if (window.confirm('Replace unreadable local progress with a fresh profile?')) user.clearLocalProgress(); }}>Start fresh</button></div>}
    <main className={examinationScreen ? 'exam-main' : 'site-main'}>
      <Routes>
        <Route path="/" element={<HomePage data={data} />} />
        <Route path="/mocks" element={<MockTestsPage data={data} />} />
        <Route path="/exam/:setId" element={<ExamPage data={data} />} />
        <Route path="/results/:attemptId" element={<ResultsPage data={data} />} />
        <Route path="/questions" element={<QuestionBankPage data={data} />} />
        <Route path="/practice" element={<PracticePage data={data} />} />
        <Route path="/syllabus" element={<SyllabusPage data={data} />} />
        <Route path="/revision" element={<RevisionPage data={data} />} />
        <Route path="/bookmarks" element={<BookmarksPage data={data} />} />
        <Route path="/progress" element={<ProgressPage data={data} />} />
        <Route path="/about" element={<AboutPage data={data} />} />
        <Route path="/learn" element={<LearningLibraryPage data={data} mode="search" />} />
        <Route path="/knowledge" element={<LearningLibraryPage data={data} mode="knowledge" />} />
        <Route path="/formulas" element={<LearningLibraryPage data={data} mode="formulas" />} />
        <Route path="/glossary" element={<LearningLibraryPage data={data} mode="glossary" />} />
        <Route path="*" element={<EmptyState title="Page not found"><Link to="/">Return to the study home</Link></EmptyState>} />
      </Routes>
    </main>
    {!examinationScreen && <Footer />}
  </>;
}

export function App() {
  return <AppDataProvider><UserStateProvider><BrowserRouter><DataGate /></BrowserRouter></UserStateProvider></AppDataProvider>;
}
