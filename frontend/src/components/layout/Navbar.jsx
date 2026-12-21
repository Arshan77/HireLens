import { Link, useNavigate } from 'react-router-dom';
import Brand from '../common/Brand';
import { useAuth } from '../../context/AuthContext';

export default function Navbar() {
  const { isAuthenticated } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="pnav-wrap wrap">
      <header className="pnav">
        <Brand />

        <nav aria-label="Sections">
          <a href="#how-it-works">How it works</a>
          <a href="#scoring">Scoring</a>
          <a href="#transparency">Method</a>
        </nav>

        <div className="actions">
          {isAuthenticated ? (
            <button type="button" className="btn btn-primary btn-sm" onClick={() => navigate('/app')}>
              Go to app
            </button>
          ) : (
            <>
              <Link to="/login" className="signin">
                Sign in
              </Link>
              <Link to="/register" className="btn btn-primary btn-sm">
                Analyze a resume
              </Link>
            </>
          )}
        </div>
      </header>
    </div>
  );
}