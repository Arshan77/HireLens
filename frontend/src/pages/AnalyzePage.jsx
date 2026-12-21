import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import AppShell from '../components/layout/AppShell';
import ErrorAlert from '../components/common/ErrorAlert';
import LoadingSpinner from '../components/common/LoadingSpinner';
import { getResumes, uploadResume } from '../api/resumes';
import { analyzeResume } from '../api/analysis';
import { Upload, CheckCircle2, AlertCircle, ArrowRight, RefreshCw, FileText } from 'lucide-react';

const MAX_BYTES = 5 * 1024 * 1024;

export default function AnalyzePage() {
  const navigate = useNavigate();

  const [resumes, setResumes] = useState([]);
  const [selectedResumeId, setSelectedResumeId] = useState('');
  const [loadingResumes, setLoadingResumes] = useState(true);

  const [uploadFile, setUploadFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState(null);
  const [uploadSuccess, setUploadSuccess] = useState(false);

  const [jobTitle, setJobTitle] = useState('');
  const [jobDescription, setJobDescription] = useState('');

  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisError, setAnalysisError] = useState(null);

  async function fetchResumes(selectId) {
    try {
      setLoadingResumes(true);
      const res = await getResumes();
      const list = res.resumes || [];
      setResumes(list);
      setSelectedResumeId((current) => selectId || current || list[0]?.id || '');
    } catch (err) {
      console.error('Error fetching resumes:', err);
    } finally {
      setLoadingResumes(false);
    }
  }

  useEffect(() => {
    fetchResumes();
  }, []);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (!file) return;

    if (file.size > MAX_BYTES) {
      setUploadError('File size exceeds 5 MB limit.');
      return;
    }

    const ext = file.name.split('.').pop().toLowerCase();
    if (ext !== 'pdf' && ext !== 'docx') {
      setUploadError('Please select a valid PDF or DOCX file.');
      return;
    }

    setUploadFile(file);
    setUploadError(null);
    setUploadSuccess(false);
  };

  const handleUploadSubmit = async () => {
    if (!uploadFile) return;

    setIsUploading(true);
    setUploadError(null);

    try {
      const newResume = await uploadResume(uploadFile);
      setUploadSuccess(true);
      setUploadFile(null);
      await fetchResumes(newResume?.id);
    } catch (err) {
      setUploadError(
        err.message ||
          "We couldn't process this file. Please check that it is a valid PDF or DOCX under 5 MB."
      );
    } finally {
      setIsUploading(false);
    }
  };

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setAnalysisError(null);

    if (!selectedResumeId) {
      setAnalysisError('Please select or upload a resume for analysis.');
      return;
    }

    if (!jobDescription || jobDescription.trim().length < 20) {
      setAnalysisError('Please provide a complete job description (at least 20 characters).');
      return;
    }

    setIsAnalyzing(true);

    try {
      const result = await analyzeResume({
        resume_id: selectedResumeId,
        job_description_text: jobDescription.trim(),
        job_title: jobTitle.trim() || undefined,
      });

      const analysisId = result?.id || result?.analysis_id;
      if (!analysisId) throw new Error('Analysis returned an unexpected response.');
      navigate(`/app/results/${analysisId}`);
    } catch (err) {
      setAnalysisError(err.message || "We couldn't complete this analysis. Please try again.");
    } finally {
      setIsAnalyzing(false);
    }
  };

  const canSubmit = Boolean(selectedResumeId) && jobDescription.trim().length >= 20 && !isAnalyzing;

  return (
    <AppShell>
      <div className="page-head">
        <div>
          <h1>New analysis</h1>
          <p>Pick a resume, paste the posting, and read the report.</p>
        </div>
      </div>

      {analysisError && (
        <div style={{ marginBottom: 16 }}>
          <ErrorAlert message={analysisError} onDismiss={() => setAnalysisError(null)} />
        </div>
      )}

      <form onSubmit={handleAnalyze}>
        <div className="two">
          <section className="panel">
            <div className="card-head">
              <span className="n">1</span>
              <h3>Resume</h3>
            </div>

            {loadingResumes ? (
              <LoadingSpinner label="Loading your resumes..." size="sm" />
            ) : (
              <>
                <label className="lbl" htmlFor="resume-select">
                  From your library
                </label>
                {resumes.length === 0 ? (
                  <p className="hint">Nothing uploaded yet. Add a file below.</p>
                ) : (
                  <select
                    id="resume-select"
                    className="input"
                    value={selectedResumeId}
                    onChange={(e) => setSelectedResumeId(e.target.value)}
                  >
                    {resumes.map((r) => {
                      const dateVal = r.uploaded_at || r.created_at;
                      const dateStr =
                        dateVal && !isNaN(new Date(dateVal).getTime())
                          ? new Date(dateVal).toLocaleDateString()
                          : '';
                      return (
                        <option key={r.id} value={r.id}>
                          {r.filename}
                          {dateStr ? ` (${dateStr})` : ''}
                        </option>
                      );
                    })}
                  </select>
                )}

                <div className="or">or upload a new file</div>

                <input
                  type="file"
                  id="resume-file-input"
                  accept=".pdf,.docx"
                  onChange={handleFileChange}
                  className="sr-only"
                />
                <label htmlFor="resume-file-input" className="drop">
                  <Upload aria-hidden="true" />
                  <b>{uploadFile ? uploadFile.name : 'Choose a PDF or DOCX'}</b>
                  <span>
                    {uploadFile
                      ? `${(uploadFile.size / 1024).toFixed(0)} KB · ready to upload`
                      : 'Up to 5 MB'}
                  </span>
                </label>

                {uploadFile && (
                  <button
                    type="button"
                    onClick={handleUploadSubmit}
                    disabled={isUploading}
                    className="btn btn-primary btn-sm"
                    style={{ marginTop: 12 }}
                  >
                    {isUploading ? (
                      <>
                        <RefreshCw className="animate-spin" aria-hidden="true" />
                        Uploading...
                      </>
                    ) : (
                      'Upload resume'
                    )}
                  </button>
                )}

                {uploadError && (
                  <p className="hint" style={{ color: 'var(--bad)', display: 'flex', gap: 6 }}>
                    <AlertCircle size={14} aria-hidden="true" /> {uploadError}
                  </p>
                )}
                {uploadSuccess && (
                  <p className="hint" style={{ color: 'var(--good)', display: 'flex', gap: 6 }}>
                    <CheckCircle2 size={14} aria-hidden="true" /> Resume uploaded and selected.
                  </p>
                )}
              </>
            )}
          </section>

          <section className="panel">
            <div className="card-head">
              <span className="n">2</span>
              <h3>The posting</h3>
            </div>

            <div className="field">
              <label className="lbl" htmlFor="jobTitle">
                Job title <span style={{ color: 'var(--ink-3)', fontWeight: 400 }}>(optional)</span>
              </label>
              <input
                id="jobTitle"
                type="text"
                className="input"
                value={jobTitle}
                onChange={(e) => setJobTitle(e.target.value)}
                placeholder="e.g. Senior backend engineer"
                maxLength={200}
              />
            </div>

            <div className="field">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
                <label className="lbl" htmlFor="jobDescription">
                  Job description
                </label>
                <span className="hint" style={{ margin: 0 }}>
                  {jobDescription.length} / 20,000
                </span>
              </div>
              <textarea
                id="jobDescription"
                className="input"
                rows={8}
                required
                maxLength={20000}
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder="Paste the full job description: responsibilities, required skills, qualifications, and any preferred experience."
              />
              <p className="hint">Include the whole posting for the most accurate skill split.</p>
            </div>
          </section>
        </div>

        <div className="action-bar">
          <p className="hint">
            <b>Weighting:</b> 40% skills · 30% wording · 15% experience · 15% structure
          </p>
          <button type="submit" className="btn btn-primary" disabled={!canSubmit}>
            {isAnalyzing ? (
              <>
                <RefreshCw className="animate-spin" aria-hidden="true" />
                Analyzing...
              </>
            ) : (
              <>
                Analyze match <ArrowRight aria-hidden="true" />
              </>
            )}
          </button>
        </div>

        {isAnalyzing && (
          <p className="hint" style={{ textAlign: 'center', marginTop: 12 }}>
            Parsing the resume, extracting skills, and scoring coverage. This takes a few seconds.
          </p>
        )}
      </form>

      <p className="hint" style={{ marginTop: 22, display: 'flex', gap: 6, alignItems: 'center' }}>
        <FileText size={13} aria-hidden="true" /> Reports are saved to your history and can be deleted at any time.
      </p>
    </AppShell>
  );
}