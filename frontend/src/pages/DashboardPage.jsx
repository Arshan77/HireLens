import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import AppShell from '../components/layout/AppShell';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorAlert from '../components/common/ErrorAlert';
import { useAuth } from '../context/AuthContext';
import { getAnalysisHistory } from '../api/analysis';
import { getResumes } from '../api/resumes';
import { ArrowRight, PlusCircle } from 'lucide-react';

function scoreClass(score) {
  if (score >= 75) return 'score s-good';
  if (score >= 50) return 'score s-mid';
  return 'score s-low';
}

export default function DashboardPage() {
  const { user } = useAuth();
  const [history, setHistory] = useState([]);
  const [resumes, setResumes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function fetchData() {
      try {
        setLoading(true);
        setError(null);
        const [historyRes, resumesRes] = await Promise.all([
          getAnalysisHistory({ limit: 5 }),
          getResumes(),
        ]);
        setHistory(historyRes.analyses || []);
        setResumes(resumesRes.resumes || []);
      } catch (err) {
        setError(err.message || 'Failed to load dashboard data.');
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  const averageScore =
    history.length > 0
      ? Math.round(history.reduce((acc, curr) => acc + (curr.overall_score || 0), 0) / history.length)
      : null;

  const name = user?.full_name?.trim() || user?.email?.split('@')[0] || 'there';

  return (
    <AppShell>
      <div className="page-head">
        <div>
          <h1>Hello, {name}.</h1>
          <p>Where your resume stands against the roles you have checked so far.</p>
        </div>
        <Link to="/app/analyze" className="btn btn-primary">
          <PlusCircle aria-hidden="true" />
          New analysis
        </Link>
      </div>

      {error && <ErrorAlert message={error} />}

      {loading ? (
        <LoadingSpinner label="Loading your overview..." />
      ) : (
        <>
          <section className="mast" aria-label="Overview numbers">
            <div className="mast-score">
              <span className="num">{averageScore !== null ? averageScore : '—'}</span>
              <span className="cap">
                <b>Average match</b> across your last {history.length || 0}{' '}
                {history.length === 1 ? 'analysis' : 'analyses'}
              </span>
            </div>
            <div className="mast-list">
              <div className="mast-item">
                <span className="num">{resumes.length}</span>
                <span className="lbl">Resumes in your library</span>
              </div>
              <div className="mast-item">
                <span className="num">{history.length}</span>
                <span className="lbl">Recent reports</span>
              </div>
            </div>
          </section>

          <div className="list-open">
            <div className="list-head">
              <h2>Recent analyses</h2>
              {history.length > 0 && (
                <Link to="/app/history" className="link">
                  View all <ArrowRight aria-hidden="true" />
                </Link>
              )}
            </div>

            {history.length === 0 ? (
              <div className="empty">
                <div className="ic" aria-hidden="true">
                  <PlusCircle size={22} />
                </div>
                <h3>No analyses yet</h3>
                <p>Upload a resume and paste a job description to get your first report.</p>
                <Link to="/app/analyze" className="btn btn-primary btn-sm">
                  Start an analysis
                </Link>
              </div>
            ) : (
              <div style={{ overflowX: 'auto' }}>
                <table className="table">
                  <thead>
                    <tr>
                      <th scope="col">Role</th>
                      <th scope="col">Resume</th>
                      <th scope="col">Date</th>
                      <th scope="col">Score</th>
                      <th scope="col" />
                    </tr>
                  </thead>
                  <tbody>
                    {history.map((item) => (
                      <tr key={item.id}>
                        <td>
                          <b>{item.job_title || 'Untitled role'}</b>
                        </td>
                        <td>{item.resume_filename || 'Resume'}</td>
                        <td className="date">{new Date(item.created_at).toLocaleDateString()}</td>
                        <td>
                          <span className={scoreClass(item.overall_score)}>
                            {Math.round(item.overall_score)}%
                          </span>
                        </td>
                        <td style={{ textAlign: 'right' }}>
                          <Link to={`/app/results/${item.id}`} className="link">
                            Open <ArrowRight aria-hidden="true" />
                          </Link>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </AppShell>
  );
}