const BARS = [
  { key: 'skill_score', name: 'Skill coverage', weight: '40%', color: 'var(--accent-strong)' },
  { key: 'text_similarity_score', name: 'Text similarity', weight: '30%', color: 'var(--accent)' },
  { key: 'experience_score', name: 'Experience', weight: '15%', color: 'var(--accent-soft)' },
  { key: 'ats_quality_score', name: 'Resume structure', weight: '15%', color: '#8FA37C' },
];

export default function ScoreBreakdownChart({ breakdown, scoreBreakdown }) {
  const data = breakdown || scoreBreakdown;
  if (!data) return null;

  return (
    <div className="big-bars">
      {BARS.map((bar) => {
        const value = Math.round(data[bar.key] || 0);
        return (
          <div className="big-bar" key={bar.key}>
            <span className="name">
              {bar.name}
              <small>weight {bar.weight}</small>
            </span>
            <span className="num">{value}%</span>
            <span
              className="trk"
              role="meter"
              aria-label={bar.name}
              aria-valuenow={value}
              aria-valuemin={0}
              aria-valuemax={100}
            >
              <i style={{ width: `${value}%`, background: bar.color }} />
            </span>
          </div>
        );
      })}
    </div>
  );
}

export { ScoreBreakdownChart };