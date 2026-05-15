import { Link, useLocation } from 'react-router-dom';

export function Sidebar() {
  const location = useLocation();
  const isActive = (path: string) => location.pathname === path;

  const navItems = [
    { path: '/dashboard',      icon: '⬡', label: 'Dashboard' },
    { path: '/command-center', icon: '◈', label: 'Command Center' },
    { path: '/governance',     icon: '◉', label: 'Governance' },
    { path: '/audit',          icon: '◧', label: 'Audit Trail' },
  ];

  return (
    <aside className="sidebar">
      <div className="sidebar-content">
        {/* Logo */}
        <div className="sidebar-header">
          <span style={{ fontSize: 16 }}>🛡️</span>
          <span className="sidebar-logo">DriftGuard<span style={{ color: 'var(--accent)', fontWeight: 400 }}>AI</span></span>
        </div>

        {/* Nav */}
        <nav className="nav-menu">
          {navItems.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              className={`nav-item${isActive(item.path) ? ' active' : ''}`}
            >
              <span style={{ fontSize: 14, opacity: 0.7 }}>{item.icon}</span>
              <span>{item.label}</span>
            </Link>
          ))}
        </nav>

        {/* Footer */}
        <div style={{
          marginTop: 'auto',
          paddingTop: 'var(--s4)',
          borderTop: '1px solid var(--border)',
          fontSize: 11,
          color: 'var(--text-3)',
        }}>
          v2.0.0
        </div>
      </div>
    </aside>
  );
}