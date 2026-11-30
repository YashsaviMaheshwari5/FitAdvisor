import React, { useEffect } from 'react';
import { Routes, Route, useLocation, Navigate } from 'react-router-dom';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import Home from './pages/Home';
import Login from './pages/Login';
import Register from './pages/Register';
import Profile from './pages/Profile';
import Workouts from './pages/Workouts';
import Diet from './pages/Diet';

export default function App() {
  const location = useLocation();

  useEffect(() => {
    // Scroll to top on navigation
    window.scrollTo(0, 0);

    // Set body class to match original template styles
    const path = location.pathname;
    document.body.className = '';
    if (path === '/profile' || path === '/login' || path === '/register') {
      document.body.classList.add('profile-page');
    } else if (path === '/workouts') {
      document.body.classList.add('workouts-page');
    } else if (path === '/diet' || path === '/diet-plan') {
      document.body.classList.add('diet-page');
    }
  }, [location.pathname]);

  const isAuthPage = location.pathname === '/login' || location.pathname === '/register';

  return (
    <div className="app-root">
      <Navbar />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/profile" element={<Profile />} />
        <Route path="/workouts" element={<Workouts />} />
        <Route path="/diet" element={<Diet />} />
        <Route path="/diet-plan" element={<Diet />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
      <Footer simple={isAuthPage} />
    </div>
  );
}
