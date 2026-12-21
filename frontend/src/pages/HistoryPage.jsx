import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import AppShell from '../components/layout/AppShell';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorAlert from '../components/common/ErrorAlert';
import { getAnalysisHistory, deleteAnalysis } from '../api/analysis';
import { Trash2, PlusCircle } from 'lucide-react';

function scoreClass(score) {
  if (score >= 75) return 'score s-good';
  if (score >= 50) return 'score s-mid';
  return 'score s-low';
}

export default function HistoryPage() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [deletingId, setDeletingId] = useState(null);
  const [confirmDeleteId, setConfirmDeleteId] = useState(null);

  useEffect(() => {
    let cancelled = false;

    async function fetchHistory() {
      try {
        setLoading(true);
        setError(null);
        const res = await getAnalysisHistory({ limit: 50 });
        if (!cancelled) setHistory(res.analyses || []);
      } catch (err) {
        if (!cancelled) setError(err.message || 'Failed to load analysis history.');
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    fetchHistory();
    return () => {
      cancelled = true;
    };
  }, []);

  const handleDelete = async (id) => {
    try {
      setDeletingId(id);
      await deleteAnalysis(id);
      setHistory((prev) => prev.filter((item) => item.id !== id));
      setConfirmDeleteId(null);
    } catch (err) {
      setError(err.message || 'Failed to delete analysis record.');
    } finally {
      setDeletingId(null);
    }
  };

  return (
    <AppShell>
      <div className="page-head">
        <div>
          <h1>History</h1>
          <p>Every report you have run, newest first.</p>
        </div>
        <Link to="/app/analyze" className="btn btn-primary">
          <PlusCircle aria-hidden="true" />
          New analysis
        </Link>
      </div>

      {error && (
        <div style={{ marginBottom: 16 }}>
          <ErrorAlert message={error} onDismiss={() => setError(null)} />
        </div>
      )}

      {loading ? (
        <LoadingSpinner label="Loading history..." />
      ) : history.length === 0 ? (
        <div className="panel empty">
          <h3>Nothing here yet</h3>
          <p>Run your first analysis and it will show up here.</p>
          <Link to="/app/analyze" className="btn btn-primary btn-sm">
            Analyze a resume
          </Link>
        </div>
      ) : (
        <div className="panel" style={{ overflowX: 'auto' }}>
          <table className="table">
            <thead>
              <tr>
                <th scope="col">Role</th>
                <th scope="col">Resume</th>
                <th scope="col">Date</th>
                <th scope="col">Score</th>
                <th scope="col" style={{ textAlign: 'right' }}>
                  <span className="sr-only">Actions</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {history.map((item) => (
                <tr key={item.id}>
                  <td>
                    <Link to={`/app/results/${item.id}`} className="link" style={{ color: 'var(--ink)' }}>
                      <b>{item.job_title || 'Untitled role'}</b>
                    </Link>
                  </td>
                  <td>{item.resume_filename || 'Resume'}</td>
                  <td className="date">
                    {new Date(item.created_at).toLocaleDateString(undefined, {
                      year: 'numeric',
                      month: 'short',
                      day: 'numeric',
                    })}
                  </td>
                  <td>
                    <span className={scoreClass(item.overall_score)}>{Math.round(item.overall_score)}%</span>
                  </td>
                  <td style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                    <Link to={`/app/results/${item.id}`} className="link" style={{ marginRight: 10 }}>
                      View
                    </Link>
                    {confirmDeleteId === item.id ? (
                      <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>
                        <span style={{ fontSize: 12, color: 'var(--bad)' }}>Delete?</span>
                        <button
                          type="button"
                          onClick={() => handleDelete(item.id)}
                          disabled={deletingId === item.id}
                          className="link"
                          style={{ background: 'none', border: 0, color: 'var(--bad)', cursor: 'pointer' }}
                        >
                          Yes
                        </button>
                        <button
                          type="button"
                          onClick={() => setConfirmDeleteId(null)}
                          className="link"
                          style={{ background: 'none', border: 0, color: 'var(--ink-3)', cursor: 'pointer' }}
                        >
                          No
                        </button>
                      </span>
                    ) : (
                      <button
                        type="button"
                        onClick={() => setConfirmDeleteId(item.id)}
                        aria-label="Delete analysis"
                        className="icon-btn"
                      >
                        <Trash2 aria-hidden="true" />
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </AppShell>
  );
}