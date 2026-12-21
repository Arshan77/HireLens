export default function LoadingSpinner({ size = 'md', label = 'Loading...' }) {
  return (
    <div className="loading" role="status" aria-live="polite">
      <div className={`spinner ${size === 'sm' ? 'sm' : ''}`} aria-hidden="true" />
      {label && <span>{label}</span>}
    </div>
  );
}

export { LoadingSpinner };