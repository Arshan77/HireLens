import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import AppShell from '../components/layout/AppShell';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorAlert from '../components/common/ErrorAlert';
import { getResumes, uploadResume, deleteResume } from '../api/resumes';
import { FileText, Upload, Trash2, ArrowRight } from 'lucide-react';

const MAX_BYTES = 5 * 1024 * 1024;

function formatDate(value) {
  return value && !isNaN(new Date(value).getTime()) ? new Date(value).toLocaleDateString() : 'Recently';
}

export default function ResumesPage() {
  const navigate = useNavigate();
  const [resumes, setResumes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [uploadFile, setUploadFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState(null);

  useEffect(() => {
    let cancelled = false;

    async function fetchResumes() {
      try {
        setLoading(true);
        setError(null);
        const res = await getResumes();
        if (!cancelled) setResumes(res.resumes || []);
      } catch (err) {
        if (!cancelled) setError(err.message || 'Failed to load uploaded resumes.');
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    fetchResumes();
    return () => {
      cancelled = true;
    };
  }, []);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    if (file.size > MAX_BYTES) {
      setUploadError('File size exceeds 5 MB limit.');
      return;
    }
    setUploadFile(file);
    setUploadError(null);
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!uploadFile) return;

    setIsUploading(true);
    setUploadError(null);
    try {
      await uploadResume(uploadFile);
      setUploadFile(null);
      const res = await getResumes();
      setResumes(res.resumes || []);
    } catch (err) {
      setUploadError(
        err.message ||
          "We couldn't process this file. Please check that it is a valid PDF or DOCX under 5 MB."
      );
    } finally {
      setIsUploading(false);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this resume? Its analyses will be removed too.')) return;
    try {
      await deleteResume(id);
      setResumes((prev) => prev.filter((r) => r.id !== id));
    } catch (err) {
      setError(err.message || 'Failed to delete resume.');
    }
  };

  return (
    <AppShell>
      <div className="page-head">
        <div>
          <h1>Resume library</h1>
          <p>PDF or DOCX, up to 5 MB each. Delete any file and its analyses go with it.</p>
        </div>
      </div>

      {error && (
        <div style={{ marginBottom: 16 }}>
          <ErrorAlert message={error} onDismiss={() => setError(null)} />
        </div>
      )}

      <section className="panel">
        <form onSubmit={handleUpload} className="upload-bar">
          <div style={{ flex: 1, minWidth: 240 }}>
            <label className="lbl" htmlFor="resume-page-upload">
              Upload a resume
            </label>
            <input
              id="resume-page-upload"
              type="file"
              accept=".pdf,.docx"
              onChange={handleFileChange}
              className="input"
              style={{ paddingTop: 9, paddingBottom: 9 }}
            />
            {uploadError && (
              <p className="hint" style={{ color: 'var(--bad)' }}>
                {uploadError}
              </p>
            )}
          </div>
          <button type="submit" className="btn btn-primary" disabled={isUploading || !uploadFile}>
            <Upload aria-hidden="true" />
            {isUploading ? 'Uploading...' : 'Upload'}
          </button>
        </form>
      </section>

      {loading ? (
        <LoadingSpinner label="Loading your library..." />
      ) : resumes.length === 0 ? (
        <div className="panel empty">
          <div className="ic" aria-hidden="true">
            <FileText size={22} />
          </div>
          <h3>No resumes yet</h3>
          <p>Upload your first file above, then run an analysis against a posting.</p>
        </div>
      ) : (
        <div className="res-grid">
          {resumes.map((resume) => {
            const isPdf =
              resume.file_type?.toLowerCase().includes('pdf') || resume.filename.endsWith('.pdf');
            return (
              <div className="rcard" key={resume.id}>
                <div className="left">
                  <span className="fi" aria-hidden="true">
                    <FileText />
                  </span>
                  <div style={{ minWidth: 0 }}>
                    <h4 title={resume.filename}>{resume.filename}</h4>
                    <small>
                      {isPdf ? 'PDF' : 'DOCX'} · {(resume.file_size / 1024).toFixed(0)} KB
                    </small>
                    <small>Uploaded {formatDate(resume.uploaded_at || resume.created_at)}</small>
                  </div>
                </div>

                <div className="acts">
                  <button
                    type="button"
                    onClick={() => navigate('/app/analyze')}
                    className="link"
                    style={{ background: 'none', border: 0, cursor: 'pointer' }}
                  >
                    Analyze <ArrowRight aria-hidden="true" />
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDelete(resume.id)}
                    className="icon-btn"
                    title="Delete resume"
                    aria-label={`Delete ${resume.filename}`}
                  >
                    <Trash2 aria-hidden="true" />
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </AppShell>
  );
}