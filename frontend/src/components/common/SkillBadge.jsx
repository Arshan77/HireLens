import { Check, X, AlertCircle } from 'lucide-react';

const ICONS = { matched: Check, missing_required: X, missing_preferred: AlertCircle };
const CLASSES = {
  matched: 'chip chip-good',
  missing_required: 'chip chip-bad',
  missing_preferred: 'chip chip-warn',
};

export default function SkillBadge({ name, skill, type = 'matched', subtext }) {
  const label = name || skill;
  const Icon = ICONS[type] || Check;
  const className = CLASSES[type] || CLASSES.matched;

  return (
    <span className={className}>
      <Icon size={12} strokeWidth={2.5} aria-hidden="true" />
      <span>{label}</span>
      {subtext && <span className="opacity-70">({subtext})</span>}
    </span>
  );
}

export { SkillBadge };