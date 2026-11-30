import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Register() {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const { register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (password.length < 6) {
      setError('Password must be at least 6 characters long.');
      return;
    }

    if (password !== confirmPassword) {
      setError('Passwords do not match. Please verify and re-enter.');
      return;
    }

    setIsSubmitting(true);
    const result = await register(name, email, password, confirmPassword);
    setIsSubmitting(false);

    if (result.success) {
      navigate('/profile');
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
              <span>🚀</span>
              <span>START YOUR JOURNEY</span>
            </div>
            <h2 style={{ fontSize: '26px', lineHeight: 1.3, marginBottom: '12px' }}>
              Create Your <span>FitAdvisor Account</span>
            </h2>
            <p
              style={{
                fontSize: '13.5px',
                color: 'var(--muted)',
                margin: 0,
                lineHeight: 1.6,
              }}
            >
              Join FitAdvisor to get custom 1–7 day workout splits, goal-specific nutrition
              timelines, and full MongoDB data synchronization.
            </p>

            <ul className="auth-features-list">
              <li className="auth-feature-item">
                <div className="auth-feature-icon">🎯</div>
                <div className="auth-feature-text">
                  <h4>Custom Target Muscles</h4>
                  <p>Select custom body parts or train all 8 with smart volume allocation.</p>
                </div>
              </li>
              <li className="auth-feature-item">
                <div className="auth-feature-icon">🥗</div>
                <div className="auth-feature-text">
                  <h4>Gym Diet Timeline</h4>
                  <p>Vegetarian &amp; Non-Vegetarian nutrition plans with meal timings.</p>
                </div>
              </li>
              <li className="auth-feature-item">
                <div className="auth-feature-icon">🔒</div>
                <div className="auth-feature-text">
                  <h4>Secure MongoDB Storage</h4>
                  <p>Your workouts and fitness history are preserved securely in MongoDB.</p>
                </div>
              </li>
            </ul>
          </div>

          <div className="auth-quote-box">
            <strong>Evidence-Based Fitness.</strong> "Structured splits and disciplined recovery
            ensure sustainable and injury-free muscle adaptation."
          </div>
        </div>

        {/* Right Form Pane */}
        <div className="auth-form-pane">
          {/* Navigation Tabs */}
          <div className="auth-tabs">
            <Link to="/login" className="auth-tab">
              Sign In
            </Link>
            <Link to="/register" className="auth-tab active">
              Sign Up
            </Link>
          </div>

          <div style={{ marginBottom: '20px' }}>
            <h1
              style={{
                fontSize: '26px',
                marginBottom: '6px',
                letterSpacing: '-0.5px',
              }}
            >
              Create <span>Account</span>
            </h1>
            <p style={{ fontSize: '13.5px', color: 'var(--muted)', margin: 0 }}>
              Enter your details below to create your free account.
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
                marginBottom: '18px',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
              }}
            >
              <span style={{ fontSize: '18px' }}>⚠️</span>
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} id="register-form">
            <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
              <div className="form-field">
                <label
                  htmlFor="name"
                  style={{
                    fontWeight: 600,
                    fontSize: '13px',
                    marginBottom: '5px',
                  }}
                >
                  Full Name
                </label>
                <div className="input-with-icon">
                  <span className="input-icon">👤</span>
                  <input
                    type="text"
                    id="name"
                    name="name"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="e.g. Alex Smith"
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
                <label
                  htmlFor="email"
                  style={{
                    fontWeight: 600,
                    fontSize: '13px',
                    marginBottom: '5px',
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
                <label
                  htmlFor="password"
                  style={{
                    fontWeight: 600,
                    fontSize: '13px',
                    marginBottom: '5px',
                  }}
                >
                  Password (min 6 characters)
                </label>
                <div className="input-with-icon">
                  <span className="input-icon">🔒</span>
                  <input
                    type={showPassword ? 'text' : 'password'}
                    id="password"
                    name="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    minLength={6}
                    placeholder="Choose a password"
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

              <div className="form-field">
                <label
                  htmlFor="confirm_password"
                  style={{
                    fontWeight: 600,
                    fontSize: '13px',
                    marginBottom: '5px',
                  }}
                >
                  Confirm Password
                </label>
                <div className="input-with-icon">
                  <span className="input-icon">🔒</span>
                  <input
                    type={showConfirmPassword ? 'text' : 'password'}
                    id="confirm_password"
                    name="confirm_password"
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    minLength={6}
                    placeholder="Re-enter password"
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
                    onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                    title={showConfirmPassword ? 'Hide password' : 'Show password'}
                    aria-label="Toggle password visibility"
                  >
                    {showConfirmPassword ? '🙈' : '👁️'}
                  </button>
                </div>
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
                {isSubmitting ? 'Creating Account...' : 'Create My Account →'}
              </button>
            </div>
          </form>

          <div
            style={{
              textAlign: 'center',
              marginTop: '20px',
              paddingTop: '16px',
              borderTop: '1px solid var(--border)',
              fontSize: '13.5px',
              color: 'var(--muted)',
            }}
          >
            Already have an account?{' '}
            <Link
              to="/login"
              style={{
                color: 'var(--accent)',
                fontWeight: 700,
                marginLeft: '4px',
                textDecoration: 'underline',
              }}
            >
              Log In Here
            </Link>
          </div>
        </div>
      </div>
    </main>
  );
}
