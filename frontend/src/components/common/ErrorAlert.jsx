import { AlertCircle, X } from 'lucide-react';

export default function ErrorAlert({ message, title = 'Something went wrong', onDismiss }) {
  if (!message) return null;

  return (
    <div className="alert" role="alert">
      <AlertCircle aria-hidden="true" />
      <div>
        <b>{title}</b>
        <p>{message}</p>
      </div>
      {onDismiss && (
        <button type="button" onClick={onDismiss} aria-label="Dismiss error">
          <X aria-hidden="true" />
        </button>
      )}
    </div>
  );
}

export { ErrorAlert };