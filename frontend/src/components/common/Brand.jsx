import { Link } from 'react-router-dom';

export function BrandMark({ className = 'brand-mark' }) {
  return (
    <svg className={className} viewBox="0 0 32 32" aria-hidden="true" focusable="false">
      <circle cx="16" cy="16" r="16" fill="var(--bm-bg, #40513B)" />
      <path
        d="M6.5 16.5c3.6-4.8 7.4-4.8 9.5 0s5.9 4.8 9.5 0"
        fill="none"
        stroke="var(--bm-fg, #EDF1D6)"
        strokeWidth="2.6"
        strokeLinecap="round"
      />
      <circle cx="16" cy="16" r="2.7" fill="var(--bm-fg, #EDF1D6)" />
    </svg>
  );
}

export default function Brand({ to = '/', className = 'brand' }) {
  return (
    <Link to={to} className={className} aria-label="HireLens home">
      <BrandMark />
      <span>HireLens</span>
    </Link>
  );
}