import { useState } from 'react';
import { Link, NavLink } from 'react-router-dom';
import { Menu, Search, X } from 'lucide-react';

const links = [
  { to: '/', label: 'Home' },
  { to: '/mocks', label: 'Mock tests' },
  { to: '/questions', label: 'Question bank' },
  { to: '/knowledge', label: 'Knowledge' },
  { to: '/formulas', label: 'Formulas' },
  { to: '/glossary', label: 'Glossary' },
  { to: '/syllabus', label: 'Syllabus' },
  { to: '/revision', label: 'Revision' },
  { to: '/progress', label: 'Progress' },
];

export function Header() {
  const [open, setOpen] = useState(false);
  return (
    <header className="site-header">
      <div className="header-inner">
        <Link className="wordmark" to="/" onClick={() => setOpen(false)} aria-label="Geomatics Engineering preparation home">
          <span className="wordmark-code">AGeE</span>
          <span className="wordmark-copy"><strong>GEOMATICS</strong><small>EXAMINATION PREPARATION</small></span>
        </Link>
        <nav className="desktop-nav" aria-label="Main navigation">
          {links.map((link) => <NavLink key={link.to} to={link.to} end={link.to === '/'} className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>{link.label}</NavLink>)}
        </nav>
        <Link className="global-search-link" to="/learn" aria-label="Search learning library"><Search size={17}/><span>Search</span><kbd> / </kbd></Link>
        <button className="mobile-menu-button" type="button" onClick={() => setOpen((value) => !value)} aria-label={open ? 'Close navigation' : 'Open navigation'} aria-expanded={open}>
          {open ? <X size={20} /> : <Menu size={20} />}
        </button>
      </div>
      {open && <nav className="mobile-nav" aria-label="Mobile navigation">
        {links.map((link) => <NavLink key={link.to} to={link.to} end={link.to === '/'} onClick={() => setOpen(false)} className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>{link.label}</NavLink>)}
      </nav>}
    </header>
  );
}
