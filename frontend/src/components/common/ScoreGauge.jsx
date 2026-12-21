const RATINGS = [
  { min: 75, tone: 'chip-good', label: 'Strong match' },
  { min: 50, tone: 'chip-warn', label: 'Moderate match' },
  { min: 0, tone: 'chip-bad', label: 'Needs work' },
];

export default function ScoreGauge({ score, label = 'Overall match', size = 'md' }) {
  const value = Math.round(score || 0);
  const rating = RATINGS.find((r) => value >= r.min);

  return (
    <div className={size === 'lg' ? 'rail-num' : undefined} style={{ textAlign: size === 'lg' ? undefined : 'center' }}>
      <b style={{ fontFamily: 'var(--serif)', fontSize: size === 'lg' ? undefined : 112, lineHeight: 0.82, color: 'var(--ink)', letterSpacing: '-.03em' }}>
        {value}
      </b>
      <span style={{ fontSize: 12, color: 'var(--ink-3)', display: 'block', marginTop: 6 }}>
        {label} · out of 100
      </span>
      <span className={`chip ${rating.tone}`} style={{ marginTop: 10 }}>
        {rating.label}
      </span>
    </div>
  );
}

export { ScoreGauge };