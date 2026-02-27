import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { authAPI } from '../services/api';
import { ErrorMessage } from '../components/Common';
import '../styles/auth.css';

interface LoginPageProps {
  onLogin: () => void;
}

interface LoginResponse {
  access_token?: string;
  token?: string;
  user?: {
    email: string;
    id?: string;
    name?: string;
  };
  email?: string;
  message?: string;
  success?: boolean;
}

export function LoginPage({ onLogin }: LoginPageProps) {
  const [email, setEmail] = useState('testuser@example.com');
  const [password, setPassword] = useState('password123');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [debugInfo, setDebugInfo] = useState('');
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setDebugInfo('');
    setLoading(true);

    try {
      if (!email || !password) {
        throw new Error('Email and password are required');
      }

      const response = await authAPI.login(email, password);
      const data: LoginResponse = response.data;

      setDebugInfo(`Response received: ${JSON.stringify(data)}`);

      // Handle different response formats
      let token = data.access_token || data.token;
      let userEmail = data.user?.email || data.email || email;
      let userName = data.user?.name || 'User';

      // Validate we got a token
      if (!token) {
        throw new Error('No authentication token received from server');
      }

      // Validate token is a string
      if (typeof token !== 'string') {
        throw new Error('Invalid token format from server');
      }

      // Store token and user info
      localStorage.setItem('authToken', token);
      localStorage.setItem('userEmail', userEmail);
      localStorage.setItem('userName', userName);

      // Call parent callback
      onLogin();

      // Navigate to dashboard
      navigate('/dashboard');

    } catch (err: any) {
      let errorMessage = 'Login failed. Please try again.';

      // Handle different error types
      if (err.response) {
        // Server responded with error status
        errorMessage = 
          err.response.data?.message ||
          err.response.data?.error ||
          err.response.statusText ||
          `Server error: ${err.response.status}`;
      } else if (err.request) {
        // Request was made but no response
        errorMessage = 'No response from server. Is the backend running at ' + 
          (import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api') + '?';
      } else {
        // Error in request setup
        errorMessage = err.message || 'Login failed';
      }

      setError(errorMessage);
      setDebugInfo(`Error details: ${JSON.stringify({
        status: err.response?.status,
        data: err.response?.data,
        message: err.message,
      })}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-background">
        <div className="auth-blob auth-blob-1"></div>
        <div className="auth-blob auth-blob-2"></div>
      </div>
      
      <div className="auth-card animate-scale-in">
        <div className="auth-header">
          <div className="auth-logo">🛡️</div>
          <h1 className="auth-title">DriftGuardAI</h1>
          <p className="auth-subtitle">AI Model Governance Platform</p>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          <div className="form-group">
            <label htmlFor="email" className="form-label">Email Address</label>
            <input
              id="email"
              type="email"
              className="form-input"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
              disabled={loading}
            />
          </div>

          <div className="form-group">
            <label htmlFor="password" className="form-label">Password</label>
            <input
              id="password"
              type="password"
              className="form-input"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
              disabled={loading}
            />
          </div>

          {error && (
            <div className="auth-error">
              <span>⚠️</span>
              <span>{error}</span>
            </div>
          )}

          {debugInfo && (
            <div 
              style={{
                padding: 'var(--spacing-3)',
                background: 'rgba(255, 255, 255, 0.05)',
                borderRadius: 'var(--radius-lg)',
                fontSize: 'var(--font-size-xs)',
                fontFamily: 'monospace',
                color: 'var(--color-text-muted)',
                maxHeight: '80px',
                overflow: 'auto',
                border: '1px solid var(--color-border)',
              }}
            >
              <strong>Debug:</strong> {debugInfo}
            </div>
          )}

          <button
            type="submit"
            className="btn btn-primary auth-submit"
            disabled={loading}
          >
            {loading ? '🔄 Logging in...' : '🔓 Sign In'}
          </button>
        </form>

        <div className="auth-footer">
          <p style={{ fontSize: 'var(--font-size-xs)', marginBottom: 'var(--spacing-2)' }}>
            Demo: demo@driftguardai.com / password123
          </p>
          <p style={{ fontSize: 'var(--font-size-xs)', color: 'var(--color-text-muted)' }}>
            API: {import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api'}
          </p>
        </div>
      </div>
    </div>
  );
}