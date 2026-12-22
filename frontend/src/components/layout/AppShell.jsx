import { useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { LayoutDashboard, FileSearch, FileText, History, Settings, LogOut } from 'lucide-react';
import { BrandMark } from '../common/Brand';
import { useAuth } from '../../context/AuthContext';

const NAV_ITEMS = [
  { name: 'Overview', to: '/app', icon: LayoutDashboard, end: true },
  { name: 'Analyze match', to: '/app/analyze', icon: FileSearch },
  { name: 'My resumes', to: '/app/resumes', icon: FileText },
  { name: 'History', to: '/app/history', icon: History },
  { name: 'Settings', to: '/app/settings', icon: Settings },
];

export default function AppShell({ children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  // The rail tucks away after a click until the pointer leaves it again.
  const [muted, setMuted] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="app">
      <aside
        className={`side${muted ? ' mute' : ''}`}
        onMouseLeave={() => setMuted(false)}
        onClick={() => setMuted(true)}
      >
        <NavLink to="/app" className="brand" aria-label="HireLens overview">
          <BrandMark />
          <span>HireLens</span>
        </NavLink>

        <nav aria-label="Main">
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) => (isActive ? 'on' : undefined)}
              title={item.name}
            >
              <item.icon aria-hidden="true" />
              <span>{item.name}</span>
            </NavLink>
          ))}
        </nav>

        <div className="spacer" />

        <div className="user">
          <span className="avatar" aria-hidden="true">
            {(user?.email || '?').slice(0, 2).toUpperCase()}
          </span>
          <div className="who">
            <b>{user?.email || 'Signed in'}</b>
            <span>Member</span>
          </div>
          <button type="button" onClick={handleLogout} title="Sign out" aria-label="Sign out">
            <LogOut aria-hidden="true" />
          </button>
        </div>
      </aside>

      <main className="main">
        <div className="main-inner">{children || <Outlet />}</div>
      </main>
    </div>
  );
}