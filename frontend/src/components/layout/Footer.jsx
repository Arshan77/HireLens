import { Link } from 'react-router-dom';

export default function Footer() {
  return (
    <footer className="pfoot wrap">
      <p>
        HireLens scores skill coverage, text overlap, experience, and structure. Nothing is sent to a third-party model.
      </p>
      <nav aria-label="Footer">
        <Link to="/register">Create account</Link>
        <Link to="/login">Sign in</Link>
        <span>&copy; {new Date().getFullYear()} HireLens</span>
      </nav>
    </footer>
  );
}