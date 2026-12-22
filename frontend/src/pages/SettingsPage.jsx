import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import AppShell from '../components/layout/AppShell';
import ErrorAlert from '../components/common/ErrorAlert';
import { useAuth } from '../context/AuthContext';

export default function SettingsPage() {
  const { user, updateProfile, changePassword, deleteAccount } = useAuth();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState(user?.full_name || '');
  const [nameStatus, setNameStatus] = useState(null);
  const [nameError, setNameError] = useState(null);
  const [savingName, setSavingName] = useState(false);

  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [passwordStatus, setPasswordStatus] = useState(null);
  const [passwordError, setPasswordError] = useState(null);
  const [savingPassword, setSavingPassword] = useState(false);

  const [deletePassword, setDeletePassword] = useState('');
  const [deleteError, setDeleteError] = useState(null);
  const [deleting, setDeleting] = useState(false);

  const handleNameSubmit = async (e) => {
    e.preventDefault();
    setNameStatus(null);
    setNameError(null);
    setSavingName(true);
    try {
      await updateProfile(fullName);
      setNameStatus('Name saved. It is used on your PDF reports.');
    } catch (err) {
      setNameError(err.message || 'Could not save your name.');
    } finally {
      setSavingName(false);
    }
  };

  const handlePasswordSubmit = async (e) => {
    e.preventDefault();
    setPasswordStatus(null);
    setPasswordError(null);

    if (newPassword !== confirmPassword) {
      setPasswordError('The new passwords do not match.');
      return;
    }
    if (newPassword.length < 8) {
      setPasswordError('New password must be at least 8 characters.');
      return;
    }
    if (new TextEncoder().encode(newPassword).length > 72) {
      setPasswordError('Password exceeds the maximum supported length (72 bytes).');
      return;
    }

    setSavingPassword(true);
    try {
      await changePassword(currentPassword, newPassword);
      setCurrentPassword('');
      setNewPassword('');
      setConfirmPassword('');
      setPasswordStatus('Password updated.');
    } catch (err) {
      setPasswordError(err.message || 'Could not update your password.');
    } finally {
      setSavingPassword(false);
    }
  };

  const handleDelete = async (e) => {
    e.preventDefault();
    setDeleteError(null);
    if (!window.confirm('Delete your account and every resume, analysis and report? This cannot be undone.')) {
      return;
    }
    setDeleting(true);
    try {
      await deleteAccount(deletePassword);
      navigate('/login', { replace: true });
    } catch (err) {
      setDeleteError(err.message || 'Could not delete your account.');
      setDeleting(false);
    }
  };

  return (
    <AppShell>
      <section className="page" aria-labelledby="settings-title">
        <header className="page-head">
          <div>
            <h1 id="settings-title">Settings</h1>
            <p>Your name, password and account.</p>
          </div>
        </header>

        <section aria-labelledby="name-title" style={{ marginBottom: 40 }}>
          <h2 id="name-title">Name on reports</h2>
          <p className="sub">Shown at the top of every PDF report. Leave blank to use your email address.</p>
          {nameError && <ErrorAlert message={nameError} title="Could not save" onDismiss={() => setNameError(null)} />}
          {nameStatus && <p className="alert-ok" role="status">{nameStatus}</p>}
          <form onSubmit={handleNameSubmit}>
            <div className="field">
              <label className="lbl" htmlFor="full_name">Full name</label>
              <input
                id="full_name"
                name="full_name"
                type="text"
                maxLength={120}
                autoComplete="name"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="input"
                placeholder="e.g. Arjun Sharma"
              />
            </div>
            <button type="submit" className="btn btn-primary" disabled={savingName}>
              {savingName ? 'Saving...' : 'Save name'}
            </button>
          </form>
        </section>

        <section aria-labelledby="password-title" style={{ marginBottom: 40 }}>
          <h2 id="password-title">Password</h2>
          <p className="sub">Signed in as {user?.email}. You will stay signed in on this device.</p>
          {passwordError && <ErrorAlert message={passwordError} title="Could not update" onDismiss={() => setPasswordError(null)} />}
          {passwordStatus && <p className="alert-ok" role="status">{passwordStatus}</p>}
          <form onSubmit={handlePasswordSubmit}>
            <div className="field">
              <label className="lbl" htmlFor="current_password">Current password</label>
              <input
                id="current_password"
                type="password"
                autoComplete="current-password"
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
                className="input"
                required
              />
            </div>
            <div className="field">
              <label className="lbl" htmlFor="new_password">New password</label>
              <input
                id="new_password"
                type="password"
                autoComplete="new-password"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                className="input"
                placeholder="At least 8 characters"
                required
              />
            </div>
            <div className="field">
              <label className="lbl" htmlFor="confirm_new_password">Confirm new password</label>
              <input
                id="confirm_new_password"
                type="password"
                autoComplete="new-password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                className="input"
                required
              />
            </div>
            <button type="submit" className="btn btn-primary" disabled={savingPassword}>
              {savingPassword ? 'Updating...' : 'Update password'}
            </button>
          </form>
        </section>

        <section aria-labelledby="danger-title" className="danger">
          <h2 id="danger-title">Delete account</h2>
          <p className="sub">
            Removes your account, uploaded resumes, analyses and reports. This cannot be undone.
          </p>
          {deleteError && <ErrorAlert message={deleteError} title="Could not delete" onDismiss={() => setDeleteError(null)} />}
          <form onSubmit={handleDelete}>
            <div className="field">
              <label className="lbl" htmlFor="delete_password">Confirm with your password</label>
              <input
                id="delete_password"
                type="password"
                autoComplete="current-password"
                value={deletePassword}
                onChange={(e) => setDeletePassword(e.target.value)}
                className="input"
                required
              />
            </div>
            <button type="submit" className="btn btn-danger" disabled={deleting}>
              {deleting ? 'Deleting...' : 'Delete my account'}
            </button>
          </form>
        </section>
      </section>
    </AppShell>
  );
}