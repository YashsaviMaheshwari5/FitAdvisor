import React from 'react';
import { Link } from 'react-router-dom';

export default function Footer({ simple = false }) {
  if (simple) {
    return (
      <footer className="footer no-print">
        <p><strong>FitAdvisor</strong> — Safe, Sustainable & Personalized Training</p>
      </footer>
    );
  }

  return (
    <footer className="footer no-print">
      <p><strong>FitAdvisor</strong> — Your Personal AI Fitness Companion</p>
      <p>
        &copy; 2026 FitAdvisor. Built for healthy living and safe training. &bull;{' '}
        <Link to="/profile" style={{ color: 'var(--accent)' }}>New Plan</Link> &bull;{' '}
        <Link to="/diet" style={{ color: 'var(--accent)' }}>Diet Plan</Link>
      </p>
    </footer>
  );
}
