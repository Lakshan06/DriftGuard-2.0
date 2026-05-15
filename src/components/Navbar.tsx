import { useNavigate } from 'react-router-dom';

interface NavbarProps {
  onLogout: () => void;
}

export function Navbar({ onLogout }: NavbarProps) {
  const navigate = useNavigate();
  const userEmail = localStorage.getItem('userEmail') || '';
  const userName = localStorage.getItem('userName') || userEmail.split('@')[0] || 'User';
  const initials = userName.slice(0, 2).toUpperCase();

  const handleLogout = () => {
    localStorage.removeItem('authToken');
    localStorage.removeItem('userEmail');
    localStorage.removeItem('userName');
    onLogout();
    navigate('/login');
  };

  return (
    <header className="header">
      {/* Left — current page hint via breadcrumb or empty */}
      <div className="header-title">
        <span style={{ color: 'var(--text-3)', fontWeight: 400 }}>AI Model Governance</span>
      </div>

      {/* Right — user info + logout */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--s4)' }}>
        {/* Avatar */}
        <div style={{
          width: 28, height: 28,
          borderRadius: '50%',
          background: 'var(--accent-dim)',
          border: '1px solid var(--accent-border)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontSize: 11, fontWeight: 600, color: 'var(--accent)',
          flexShrink: 0,
        }}>
          {initials}
        </div>

        {/* Email */}
        <span style={{ fontSize: 12, color: 'var(--text-3)' }}>
          {userEmail}
        </span>

        {/* Logout */}
        <button onClick={handleLogout} className="btn btn-secondary btn-sm">
          Sign out
        </button>
      </div>
    </header>
  );
}