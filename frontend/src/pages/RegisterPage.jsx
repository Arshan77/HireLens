import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import ErrorAlert from '../components/common/ErrorAlert';
import Brand from '../components/common/Brand';

export default function RegisterPage() {
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const { register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    if (!email || !password || !confirmPassword) {
      setError('Please fill in all fields.');
      return;
    }

    if (password !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }

    if (password.length < 8) {
      setError('Password must be at least 8 characters long.');
      return;
    }

    if (new TextEncoder().encode(password).length > 72) {
      setError('Password exceeds maximum supported length (72 bytes).');
      return;
    }

    setLoading(true);
    try {
      await register(email, password, fullName.trim());
      navigate('/app', { replace: true });
    } catch (err) {
      if (err?.status === 429) {
        setError('Too many accounts created from this network. Please try again later.');
      } else if (err?.status === 0) {
        setError('Cannot reach the server. Check your connection and try again.');
      } else {
        setError(err.message || 'Registration failed. Please try again.');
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
            Score first, <em>then</em> apply.
          </h2>
          <blockquote style={{ marginTop: 24 }}>
            “Keep every report. Compare a resume draft against the one that finally got you the call.”
            <b>Your history stays private</b>
          </blockquote>
        </div>
      </aside>

      <div className="auth-main">
        <div className="auth-card">
          <h1>Create an account</h1>
          <p className="sub">
            Already have one? <Link to="/login">Sign in</Link>
          </p>

          {error && (
            <div style={{ marginBottom: 20 }}>
              <ErrorAlert message={error} onDismiss={() => setError(null)} />
            </div>
          )}

          <form onSubmit={handleSubmit} noValidate>
            <div className="field">
              <label className="lbl" htmlFor="fullName">
                Full name <span className="opt">(optional)</span>
              </label>
              <input
                id="fullName"
                name="fullName"
                type="text"
                maxLength={120}
                autoComplete="name"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="input"
                placeholder="Used on your reports"
              />
            </div>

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
                autoComplete="new-password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="input"
                placeholder="At least 8 characters"
              />
            </div>

            <div className="field">
              <label className="lbl" htmlFor="confirmPassword">
                Confirm password
              </label>
              <input
                id="confirmPassword"
                name="confirmPassword"
                type="password"
                autoComplete="new-password"
                required
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                className="input"
                placeholder="Repeat your password"
              />
            </div>

            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Creating account...' : 'Create account'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}