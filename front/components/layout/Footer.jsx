import { Link } from "react-router-dom";
import "./Footer.css";

// Footer na dnu svake stranice. Stavke sa "(add later)" treba popuniti kasnije.
export default function Footer() {
  return (
    <footer className="site-footer">
      <div className="site-footer-inner">
        <div className="site-footer-column">
          <p className="site-footer-brand">PR Hiking</p>
          <p className="site-footer-text">Find, rate and share mountain trails.</p>
        </div>

        <div className="site-footer-column">
          <p className="site-footer-heading">Explore</p>
          <Link to="/trails" className="site-footer-link">Trails</Link>
          <span className="site-footer-text">About us (add later)</span>
        </div>

        <div className="site-footer-column">
          <p className="site-footer-heading">Contact</p>
          <span className="site-footer-text">Email (add later)</span>
          <span className="site-footer-text">Social media (add later)</span>
        </div>
      </div>

      <p className="site-footer-copy">© {new Date().getFullYear()} PR Hiking</p>
    </footer>
  );
}
