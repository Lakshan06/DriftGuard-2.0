import { useNavigate } from 'react-router-dom';

interface NavbarProps {
  onLogout: () => void;
}

export function Navbar({ onLogout }: NavbarProps) {
  const navigate = useNavigate();
  const userEmail = localStorage.getItem('userEmail') || 'User';
  const userName = localStorage.getItem('userName') || userEmail.split('@')[0];

  const handleLogout = () => {
    localStorage.removeItem('authToken');
    localStorage.removeItem('userEmail');
    localStorage.removeItem('userName');
    onLogout();
    navigate('/login');
  };

  return (
    <header className="header">
      <div className="header-title">
        <span style={{ fontSize: 'var(--font-size-2xl)' }}>🛡️</span>
        <span style={{ color: 'var(--color-text-primary)' }}>DriftGuardAI</span>
      </div>
      <div className="flex items-center gap-6" style={{ marginLeft: 'auto' }}>
        <div className="flex flex-col items-end">
          <span 
            style={{ 
              fontSize: 'var(--font-size-sm)', 
              fontWeight: 'var(--font-weight-semibold)',
              color: 'var(--color-text-primary)',
              letterSpacing: '0.3px'
            }}
          >
            {userName}
          </span>
          <span 
            style={{ 
              fontSize: 'var(--font-size-xs)',
              color: 'var(--color-text-secondary)',
              letterSpacing: '0.2px'
            }}
          >
            {userEmail}
          </span>
        </div>
        <button onClick={handleLogout} className="btn-secondary btn-sm">
          Logout
        </button>
      </div>
    </header>
  );
}