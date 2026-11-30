import React, { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const successMessage = location.state?.message;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setIsSubmitting(true);

    const result = await login(email, password);
    setIsSubmitting(false);

    if (result.success) {
      if (result.user.has_workout) {
        navigate('/workouts');
      } else {
        navigate('/profile');
      }
    } else {
      setError(result.error);
    }
  };

  return (
    <main className="container auth-wrapper">
      <div className="auth-split-grid">
        {/* Left Showcase Pane */}
        <div className="auth-showcase-pane">
          <div>
            <div
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '8px',
                padding: '5px 12px',
                background: 'rgba(145, 186, 255, 0.12)',
                border: '1px solid rgba(145, 186, 255, 0.25)',
                borderRadius: '20px',
                fontSize: '12px',
                fontWeight: 700,
                color: 'var(--accent)',
                marginBottom: '20px',
              }}
            >
              <span>⚡</span>
              <span>MEMBER PORTAL</span>
            </div>
            <h2 style={{ fontSize: '26px', lineHeight: 1.3, marginBottom: '12px' }}>
              Your Personal <span>Fitness Blueprint</span>
            </h2>
            <p
              style={{
                fontSize: '13.5px',
                color: 'var(--muted)',
                margin: 0,
                lineHeight: 1.6,
              }}
            >
              Log in to retrieve your customized workout splits, calibrated daily
              macronutrient targets, and AI coach recommendations.
            </p>

            <ul className="auth-features-list">
              <li className="auth-feature-item">
                <div className="auth-feature-icon">🏋️</div>
                <div className="auth-feature-text">
                  <h4>Adaptive 1–7 Day Splits</h4>
                  <p>Synergistic muscle group distribution with 48–72h recovery balance.</p>
                </div>
              </li>
              <li className="auth-feature-item">
                <div className="auth-feature-icon">🥗</div>
                <div className="auth-feature-text">
                  <h4>6-Meal Gym Nutrition Blueprint</h4>
                  <p>Evidence-based meal schedules tailored for Fat Loss, Muscle Gain, or Fitness.</p>
                </div>
              </li>
              <li className="auth-feature-item">
                <div className="auth-feature-icon">☁️</div>
                <div className="auth-feature-text">
                  <h4>MongoDB Cloud Sync</h4>
                  <p>Your biometric metrics and workout routines are saved securely in MongoDB.</p>
                </div>
              </li>
            </ul>
          </div>

          <div className="auth-quote-box">
            <strong>Consistency &gt; Perfection.</strong> "Adhering to clean nutrition and
            structured progression produces lasting transformation."
          </div>
        </div>

        {/* Right Form Pane */}
        <div className="auth-form-pane">
          {/* Navigation Tabs */}
          <div className="auth-tabs">
            <Link to="/login" className="auth-tab active">
              Sign In
            </Link>
            <Link to="/register" className="auth-tab">
              Sign Up
            </Link>
          </div>

          <div style={{ marginBottom: '22px' }}>
            <h1
              style={{
                fontSize: '26px',
                marginBottom: '6px',
                letterSpacing: '-0.5px',
              }}
            >
              Welcome <span>Back</span>
            </h1>
            <p style={{ fontSize: '13.5px', color: 'var(--muted)', margin: 0 }}>
              Enter your email and password to access your dashboard.
            </p>
          </div>

          {error && (
            <div
              className="alert-error"
              style={{
                background: 'rgba(239, 68, 68, 0.15)',
                border: '1px solid rgba(239, 68, 68, 0.4)',
                color: '#fca5a5',
                padding: '12px 14px',
                borderRadius: '10px',
                fontSize: '13.5px',
                marginBottom: '20px',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
              }}
            >
              <span style={{ fontSize: '18px' }}>⚠️</span>
              <span>{error}</span>
            </div>
          )}

          {successMessage && (
            <div
              style={{
                background: 'rgba(16, 185, 129, 0.15)',
                border: '1px solid rgba(16, 185, 129, 0.4)',
                color: '#6ee7b7',
                padding: '12px 14px',
                borderRadius: '10px',
                fontSize: '13.5px',
                marginBottom: '20px',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
              }}
            >
              <span style={{ fontSize: '18px' }}>✅</span>
              <span>{successMessage}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} id="login-form">
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              <div className="form-field">
                <label
                  htmlFor="email"
                  style={{
                    fontWeight: 600,
                    fontSize: '13px',
                    marginBottom: '6px',
                  }}
                >
                  Email Address
                </label>
                <div className="input-with-icon">
                  <span className="input-icon">✉️</span>
                  <input
                    type="email"
                    id="email"
                    name="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="alex@example.com"
                    required
                    autoFocus
                    style={{
                      background: '#0b1526',
                      borderColor: '#34445e',
                      color: 'var(--white)',
                      borderRadius: '10px',
                    }}
                  />
                </div>
              </div>

              <div className="form-field">
                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    marginBottom: '6px',
                  }}
                >
                  <label
                    htmlFor="password"
                    style={{
                      fontWeight: 600,
                      fontSize: '13px',
                      marginBottom: 0,
                    }}
                  >
                    Password
                  </label>
                </div>
                <div className="input-with-icon">
                  <span className="input-icon">🔒</span>
                  <input
                    type={showPassword ? 'text' : 'password'}
                    id="password"
                    name="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Enter your password"
                    required
                    style={{
                      background: '#0b1526',
                      borderColor: '#34445e',
                      color: 'var(--white)',
                      borderRadius: '10px',
                    }}
                  />
                  <button
                    type="button"
                    className="password-toggle-btn"
                    onClick={() => setShowPassword(!showPassword)}
                    title={showPassword ? 'Hide password' : 'Show password'}
                    aria-label="Toggle password visibility"
                  >
                    {showPassword ? '🙈' : '👁️'}
                  </button>
                </div>
              </div>

              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  fontSize: '13px',
                  color: 'var(--muted)',
                  marginTop: '-4px',
                }}
              >
                <label
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '8px',
                    cursor: 'pointer',
                    userSelect: 'none',
                  }}
                >
                  <input
                    type="checkbox"
                    name="remember"
                    defaultChecked
                    style={{
                      accentColor: 'var(--accent)',
                      width: '16px',
                      height: '16px',
                      cursor: 'pointer',
                    }}
                  />
                  <span>Remember my session</span>
                </label>
                <span style={{ fontSize: '12px', color: 'var(--muted)' }}>
                  MongoDB Protected
                </span>
              </div>

              <button
                type="submit"
                className="btn"
                disabled={isSubmitting}
                style={{
                  width: '100%',
                  padding: '13px',
                  fontSize: '15px',
                  fontWeight: 700,
                  marginTop: '6px',
                  cursor: isSubmitting ? 'not-allowed' : 'pointer',
                  opacity: isSubmitting ? 0.7 : 1,
                }}
              >
                {isSubmitting ? 'Logging In...' : 'Log In to Account →'}
              </button>
            </div>
          </form>

          <div
            style={{
              textAlign: 'center',
              marginTop: '22px',
              paddingTop: '18px',
              borderTop: '1px solid var(--border)',
              fontSize: '13.5px',
              color: 'var(--muted)',
            }}
          >
            Don't have an account yet?{' '}
            <Link
              to="/register"
              style={{
                color: 'var(--accent)',
                fontWeight: 700,
                marginLeft: '4px',
                textDecoration: 'underline',
              }}
            >
              Create an Account (Sign Up)
            </Link>
          </div>
        </div>
      </div>
    </main>
  );
}
