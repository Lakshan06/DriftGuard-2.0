import { Link, useLocation } from 'react-router-dom';

export function Sidebar() {
  const location = useLocation();

  const isActive = (path: string) => location.pathname === path;

  return (
    <aside className="sidebar">
      <div className="sidebar-content">
        <div className="sidebar-header">
          <span className="sidebar-logo">DriftGuard</span>
        </div>
        <nav className="nav-menu">
          <Link
            to="/dashboard"
            className={`nav-item ${isActive('/dashboard') ? 'active' : ''}`}
          >
            <span style={{ fontSize: 'var(--font-size-xl)' }}>📊</span>
            <span style={{ color: 'inherit' }}>Dashboard</span>
          </Link>
          <Link
            to="/command-center"
            className={`nav-item ${isActive('/command-center') ? 'active' : ''}`}
          >
            <span style={{ fontSize: 'var(--font-size-xl)' }}>🎯</span>
            <span style={{ color: 'inherit' }}>Command Center</span>
          </Link>
          <Link
            to="/governance"
            className={`nav-item ${isActive('/governance') ? 'active' : ''}`}
          >
            <span style={{ fontSize: 'var(--font-size-xl)' }}>⚖️</span>
            <span style={{ color: 'inherit' }}>Governance</span>
          </Link>
          <Link
            to="/audit"
            className={`nav-item ${isActive('/audit') ? 'active' : ''}`}
          >
            <span style={{ fontSize: 'var(--font-size-xl)' }}>📋</span>
            <span style={{ color: 'inherit' }}>Audit Trail</span>
          </Link>
        </nav>
      </div>
    </aside>
  );
}