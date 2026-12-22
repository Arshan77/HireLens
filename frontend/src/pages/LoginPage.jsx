import { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import ErrorAlert from '../components/common/ErrorAlert';
import Brand from '../components/common/Brand';

export default function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const from = location.state?.from?.pathname || '/app';

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    if (!email || !password) {
      setError('Please fill in all fields.');
      return;
    }

    setLoading(true);
    try {
      await login(email, password);
      navigate(from, { replace: true });
    } catch (err) {
      // A 429 or a network failure is not a credentials problem; say so plainly.
      if (err?.status === 429) {
        setError('Too many sign-in attempts. Please wait a few minutes and try again.');
      } else if (err?.status === 0) {
        setError('Cannot reach the server. Check your connection and try again.');
      } else {
        setError(err.message || 'Login failed. Please check your credentials.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth">
      <aside className="auth-side">
        <Brand />
        <div style={{ position: 'relative', zIndex: 1 }}>
          <h2>
            The gap is usually <em>one line</em> away.
          </h2>
          <blockquote style={{ marginTop: 24 }}>
            “We screen on required skills first. Your report shows exactly which ones are missing.”
            <b>How HireLens scores</b>
          </blockquote>
        </div>
      </aside>

      <div className="auth-main">
        <div className="auth-card">
          <h1>Welcome back</h1>
          <p className="sub">
            New here? <Link to="/register">Create an account</Link>
          </p>

          {error && (
            <div style={{ marginBottom: 20 }}>
              <ErrorAlert message={error} onDismiss={() => setError(null)} />
            </div>
          )}

          <form onSubmit={handleSubmit} noValidate>
            <div className="field">
              <label className="lbl" htmlFor="email">
                Email address
              </label>
              <input
                id="email"
                name="email"
                type="email"
                autoComplete="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="input"
                placeholder="you@example.com"
              />
            </div>

            <div className="field">
              <label className="lbl" htmlFor="password">
                Password
              </label>
              <input
                id="password"
                name="password"
                type="password"
                autoComplete="current-password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="input"
                placeholder="Your password"
              />
            </div>

            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Signing in...' : 'Sign in'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}