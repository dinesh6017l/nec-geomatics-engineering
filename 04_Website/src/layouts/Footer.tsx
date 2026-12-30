import { Link } from 'react-router-dom';

export function Footer() {
  return <footer className="site-footer">
    <div><p className="footer-title">Geomatics Engineering</p><p className="footer-note">Independent examination-preparation project · syllabus-aligned study material</p></div>
    <div className="footer-links"><Link to="/about">About this project</Link><Link to="/syllabus">Official syllabus map</Link><span>Local-first · no account required</span></div>
    <p className="disclaimer">Not an official Nepal Engineering Council website. Confirm the current examination notice and legal standards with NEC before the examination.</p>
  </footer>;
}
