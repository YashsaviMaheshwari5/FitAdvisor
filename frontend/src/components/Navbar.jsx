import React from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Navbar() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  const handleLogout = async (e) => {
    e.preventDefault();
    await logout();
    navigate('/login');
  };

  const isHome = location.pathname === '/';
  const isDiet = location.pathname === '/diet';
  const isProfile = location.pathname === '/profile';
  const isWorkouts = location.pathname === '/workouts';

  return (
    <header className="navbar no-print">
      <Link to="/" className="brand">
        <span className="brand-mark">F</span>
        <span>FitAdvisor</span>
      </Link>
      <nav className="nav-links">
        {isHome ? (
          <a href="#features">Features</a>
        ) : (
          <Link to="/">Home</Link>
        )}
        <Link to="/diet" className={isDiet ? 'active-nav' : ''}>
          Diet Plan
        </Link>

        {user ? (
          <>
            <Link to="/workouts" className={isWorkouts ? 'active-nav' : ''}>
              My Workout
            </Link>
            <Link to="/profile" className="btn btn-sm">
              {isWorkouts ? 'New Plan' : 'Plan Workout'}
            </Link>
            <span
              style={{
                color: 'var(--accent)',
                fontWeight: 700,
                fontSize: '13.5px',
                padding: '4px 8px',
              }}
            >
              👋 {user.name}
            </span>
            <button
              onClick={handleLogout}
              className="btn btn-secondary btn-sm"
              style={{
                padding: '6px 14px',
                fontSize: '13px',
                background: 'transparent',
                cursor: 'pointer',
              }}
            >
              Logout
            </button>
          </>
        ) : (
          <>
            <Link to="/profile" className="btn btn-sm" style={{ padding: '6px 14px', fontSize: '13px' }}>
              Plan Workout
            </Link>
            <Link
              to="/login"
              className="btn btn-secondary btn-sm"
              style={{ padding: '6px 14px', fontSize: '13px' }}
            >
              Login
            </Link>
            <Link
              to="/register"
              className="btn btn-sm"
              style={{ padding: '6px 14px', fontSize: '13px' }}
            >
              Sign Up
            </Link>
          </>
        )}
      </nav>
    </header>
  );
}
