export default function StatCard({ title, value, subtitle, description }) {
  return (
    <div className="mast-item">
      <span className="num">{value}</span>
      <span className="lbl">{title}</span>
      {(subtitle || description) && (
        <span className="lbl" style={{ marginTop: 2, fontSize: 12 }}>
          {subtitle || description}
        </span>
      )}
    </div>
  );
}

export { StatCard };