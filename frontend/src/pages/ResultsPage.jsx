import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import AppShell from '../components/layout/AppShell';
import ScoreBreakdownChart from '../components/charts/ScoreBreakdownChart';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorAlert from '../components/common/ErrorAlert';
import { getAnalysisById, downloadAnalysisPdf } from '../api/analysis';
import { ArrowLeft, Download, Layers } from 'lucide-react';

function statusChip(status) {
  if (status === 'aligned' || status === 'exceeds_requirement') {
    return <span className="chip chip-good">Aligned</span>;
  }
  if (status === 'below_requirement') {
    return <span className="chip chip-warn">Gap</span>;
  }
  return <span className="chip chip-soft">Not detected</span>;
}

function priorityChip(priority) {
  const value = (priority || '').toLowerCase();
  if (value === 'high') return <span className="chip chip-bad">High</span>;
  if (value === 'medium') return <span className="chip chip-warn">Medium</span>;
  return <span className="chip chip-soft">Low</span>;
}

function fitChip(fitLevel) {
  if (fitLevel === 'Strong fit') return <span className="chip chip-good">{fitLevel}</span>;
  if (fitLevel === 'Good fit') return <span className="chip chip-good">{fitLevel}</span>;
  if (fitLevel === 'Moderate fit') return <span className="chip chip-warn">{fitLevel}</span>;
  return <span className="chip chip-soft">{fitLevel}</span>;
}

function formatYears(value) {
  return value === null || value === undefined ? 'Not specified' : `${value} years`;
}

export default function ResultsPage() {
  const { analysisId } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [downloadingPdf, setDownloadingPdf] = useState(false);
  const [pdfError, setPdfError] = useState(null);

  const handleDownloadPdf = async () => {
    try {
      setDownloadingPdf(true);
      setPdfError(null);
      const blob = await downloadAnalysisPdf(analysisId);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `HireLens_Analysis_${analysisId.slice(0, 8)}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setPdfError(err.message || 'Failed to download PDF report.');
    } finally {
      setDownloadingPdf(false);
    }
  };

  useEffect(() => {
    let cancelled = false;

    async function fetchAnalysis() {
      try {
        setLoading(true);
        setError(null);
        const res = await getAnalysisById(analysisId);
        if (!cancelled) setData(res);
      } catch (err) {
        if (!cancelled) setError(err.message || 'Failed to load analysis results.');
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    if (analysisId) fetchAnalysis();
    return () => {
      cancelled = true;
    };
  }, [analysisId]);

  if (loading) {
    return (
      <AppShell>
        <LoadingSpinner label="Retrieving your report..." />
      </AppShell>
    );
  }

  if (error || !data) {
    return (
      <AppShell>
        <Link to="/app/history" className="link" style={{ marginBottom: 16, display: 'inline-flex' }}>
          <ArrowLeft aria-hidden="true" /> Back to history
        </Link>
        <ErrorAlert message={error || 'Analysis results could not be loaded.'} />
      </AppShell>
    );
  }

  const {
    overall_score,
    score_breakdown,
    weights,
    matching_skills = [],
    missing_required_skills = [],
    missing_preferred_skills = [],
    experience_alignment,
    education_alignment,
    ats_breakdown,
    recommendations = [],
    prioritized_skill_gaps = [],
    role_recommendations = [],
    ats_recommendations = [],
    unified_recommendations = [],
  } = data;

  const atsDetails = ats_breakdown?.details || {};
  const rounded = Math.round(overall_score || 0);
  const verdict =
    rounded >= 75 ? 'Strong match' : rounded >= 50 ? 'Moderate match' : 'Needs work';

  return (
    <AppShell>
      <Link to="/app/history" className="link" style={{ marginBottom: 14, display: 'inline-flex' }}>
        <ArrowLeft aria-hidden="true" /> Back to history
      </Link>

      <div className="res">
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14, minWidth: 0 }}>
          <section className="panel res-hero">
            <div>
              <h1>{data.job_title || 'Untitled role'}</h1>
              <p className="meta">
                Resume report · {new Date(data.created_at || Date.now()).toLocaleDateString()} · ID{' '}
                <span className="mono">{analysisId.slice(0, 8)}</span>
              </p>
            </div>
            <button
              type="button"
              onClick={handleDownloadPdf}
              disabled={downloadingPdf}
              className="btn btn-sm"
              style={{ background: 'var(--canvas)', color: 'var(--ink)' }}
            >
              <Download aria-hidden="true" />
              {downloadingPdf ? 'Preparing...' : 'Download PDF report'}
            </button>
          </section>
          {pdfError && <ErrorAlert message={pdfError} onDismiss={() => setPdfError(null)} />}

          <section className="panel">
            <div className="sec-title">
              <h2>Score breakdown</h2>
              <span className="meta">weighted total {rounded}/100</span>
            </div>
            <ScoreBreakdownChart scoreBreakdown={score_breakdown} />
          </section>

          <section className="panel">
            <div className="sec-title">
              <h2>Role Recommendations (Taxonomy Fit)</h2>
              <span className="meta">independent of this posting</span>
            </div>
            {role_recommendations.length === 0 ? (
              <p className="hint">No role profiles scored.</p>
            ) : (
              <div className="roles">
                {role_recommendations.slice(0, 5).map((roleItem) => (
                  <div key={roleItem.role}>
                    <div className="role">
                      <span className="rn">{roleItem.role}</span>
                      <span className="trk">
                        <i style={{ width: `${Math.round(roleItem.score)}%` }} />
                      </span>
                      <span className="rs">{Math.round(roleItem.score)}%</span>
                    </div>
                    <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', margin: '6px 0 0 0' }}>
                      {fitChip(roleItem.fit_level)}
                      {roleItem.matched_skills.slice(0, 5).map((skill) => (
                        <span key={skill} className="chip chip-good">
                          {skill}
                        </span>
                      ))}
                      {roleItem.missing_core_skills.slice(0, 3).map((skill) => (
                        <span key={skill} className="chip chip-outline">
                          {skill}
                        </span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>

          <section className="panel">
            <div className="sec-title">
              <h2>Skills</h2>
              <span className="meta">
                {matching_skills.length} matched · {missing_required_skills.length} required missing
              </span>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
              <div>
                <p className="lbl">Matching skills</p>
                {matching_skills.length === 0 ? (
                  <p className="hint">No matching skills detected.</p>
                ) : (
                  <div className="chips">
                    {matching_skills.map((skill) => (
                      <span key={skill} className="chip chip-good">
                        {skill}
                      </span>
                    ))}
                  </div>
                )}
              </div>

              <div>
                <p className="lbl">Missing required skills</p>
                {missing_required_skills.length === 0 ? (
                  <p className="hint" style={{ color: 'var(--good)' }}>
                    Every required skill is present in your resume.
                  </p>
                ) : (
                  <div className="chips">
                    {missing_required_skills.map((skill) => (
                      <span key={skill} className="chip chip-bad">
                        {skill}
                      </span>
                    ))}
                  </div>
                )}
              </div>

              {missing_preferred_skills.length > 0 && (
                <div>
                  <p className="lbl">Missing preferred skills</p>
                  <div className="chips">
                    {missing_preferred_skills.map((skill) => (
                      <span key={skill} className="chip chip-warn">
                        {skill}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </section>

          {prioritized_skill_gaps.length > 0 && (
            <section className="panel">
              <div className="sec-title">
                <h2>Prioritized Skill Gaps & Recommendations</h2>
                <span className="meta">{prioritized_skill_gaps.length} gaps</span>
              </div>
              {prioritized_skill_gaps.map((gap) => (
                <div className="gap" key={gap.skill}>
                  <div className="top">
                    <div className="tags">
                      <span className="name">{gap.skill}</span>
                      <span className="chip chip-soft">{gap.category}</span>
                      <span className="chip chip-soft">{gap.required_or_preferred}</span>
                    </div>
                    {priorityChip(gap.priority)}
                  </div>
                  <p>{gap.reason}</p>
                  <p>
                    <b>Action:</b> {gap.action}
                  </p>
                </div>
              ))}
            </section>
          )}

          <div className="two-col">
            <section className="panel">
              <div className="sec-title" style={{ marginBottom: 12 }}>
                <h2 style={{ fontSize: 26 }}>Experience</h2>
                <span className="meta">{statusChip(experience_alignment?.status)}</span>
              </div>
              <div className="kv">
                <span>Required</span>
                <b>{formatYears(experience_alignment?.required_years)}</b>
              </div>
              <div className="kv">
                <span>Detected</span>
                <b>{formatYears(experience_alignment?.candidate_years)}</b>
              </div>
              <p className="hint" style={{ marginTop: 10 }}>
                {experience_alignment?.explanation || 'Not enough information detected.'}
              </p>
            </section>

            <section className="panel">
              <div className="sec-title" style={{ marginBottom: 12 }}>
                <h2 style={{ fontSize: 26 }}>Education</h2>
                <span className="meta">{statusChip(education_alignment?.status)}</span>
              </div>
              <div className="kv">
                <span>Required</span>
                <b>{education_alignment?.required_degree || 'Not specified'}</b>
              </div>
              <div className="kv">
                <span>Detected</span>
                <b>{education_alignment?.candidate_degree || 'Not specified'}</b>
              </div>
              <p className="hint" style={{ marginTop: 10 }}>
                {education_alignment?.explanation || 'Not enough information detected.'}
              </p>
            </section>
          </div>

          <section className="panel">
            <div className="sec-title">
              <h2>Resume structure</h2>
              <span className="meta">
                {ats_breakdown?.score !== undefined ? Math.round(ats_breakdown.score) : 0} / 100
              </span>
            </div>

            <div className="ats-mini">
              <div>
                <span>Sections</span>
                <b>{Math.round(atsDetails.section_completeness_score || 0)}%</b>
              </div>
              <div>
                <span>Action verbs</span>
                <b>{Math.round(atsDetails.action_verb_score || 0)}%</b>
              </div>
              <div>
                <span>Metrics</span>
                <b>{atsDetails.metrics_count || 0}</b>
              </div>
            </div>

            <p className="hint">
              <b>Sections found:</b>{' '}
              {atsDetails.sections_found?.length ? atsDetails.sections_found.join(', ') : 'None'}
            </p>
            {atsDetails.sections_missing?.length > 0 && (
              <p className="hint" style={{ color: 'var(--warn)' }}>
                <b>Missing sections:</b> {atsDetails.sections_missing.join(', ')}
              </p>
            )}

            {ats_recommendations.length > 0 && (
              <>
                <div className="sec-title" style={{ marginTop: 20 }}>
                  <h2 style={{ fontSize: 24 }}>ATS Optimization Advice</h2>
                </div>
                {ats_recommendations.map((rec) => (
                  <div className="gap" key={rec.title}>
                    <div className="top">
                      <span className="name">{rec.title}</span>
                      {priorityChip(rec.priority)}
                    </div>
                    <p>{rec.issue}</p>
                    <p>
                      <b>Action:</b> {rec.action}
                    </p>
                  </div>
                ))}
              </>
            )}
          </section>

          {unified_recommendations.length > 0 ? (
            <section className="panel">
              <div className="sec-title">
                <h2>Unified Improvement Recommendations</h2>
                <span className="meta">{unified_recommendations.length} items</span>
              </div>
              {unified_recommendations.map((rec, i) => (
                <div className="gap" key={`${rec.title}-${i}`}>
                  <div className="top">
                    <div className="tags">
                      <span className="name">
                        {i + 1}. {rec.title}
                      </span>
                      <span className="chip chip-soft">{rec.type}</span>
                    </div>
                    {priorityChip(rec.priority)}
                  </div>
                  <p>{rec.reason}</p>
                  <p>
                    <b>Action:</b> {rec.action}
                  </p>
                </div>
              ))}
            </section>
          ) : (
            recommendations.length > 0 && (
              <section className="panel">
                <div className="sec-title">
                  <h2>Recommendations</h2>
                  <span className="meta">
                    <Layers size={13} aria-hidden="true" />
                  </span>
                </div>
                {recommendations.map((rec, i) => (
                  <div className="gap" key={`${rec}-${i}`}>
                    <p>
                      <b>{i + 1}.</b> {rec}
                    </p>
                  </div>
                ))}
              </section>
            )
          )}
        </div>

        <aside className="res-rail">
          <section className="panel">
            <div className="rail-num">
              <b>{rounded}</b>
              <span>overall match · out of 100</span>
            </div>
            <span className={rounded >= 75 ? 'chip chip-good' : rounded >= 50 ? 'chip chip-warn' : 'chip chip-bad'} style={{ marginTop: 12 }}>
              {verdict}
            </span>
          </section>

          <section className="panel">
            <p className="lbl">How it is weighted</p>
            <ul className="weights">
              <li>
                Skill coverage <b>{((weights?.skill || 0.4) * 100).toFixed(0)}%</b>
              </li>
              <li>
                Text similarity <b>{((weights?.text_similarity || 0.3) * 100).toFixed(0)}%</b>
              </li>
              <li>
                Experience <b>{((weights?.experience || 0.15) * 100).toFixed(0)}%</b>
              </li>
              <li>
                Structure <b>{((weights?.ats || 0.15) * 100).toFixed(0)}%</b>
              </li>
            </ul>
            <p className="hint" style={{ marginTop: 10 }}>
              Text similarity uses normalized term-frequency cosine. No model is involved.
            </p>
          </section>
        </aside>
      </div>
    </AppShell>
  );
}