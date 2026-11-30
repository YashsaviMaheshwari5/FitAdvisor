import React, { createContext, useContext, useState, useEffect } from 'react';
import { apiUrl } from '../api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [hasWorkout, setHasWorkout] = useState(false);
  const [workoutId, setWorkoutId] = useState(null);
  const [loading, setLoading] = useState(true);

  const checkAuth = async () => {
    try {
      const res = await fetch(apiUrl('/api/me'), {
        credentials: 'include',
      });
      if (res.ok) {
        const data = await res.json();
        if (data.authenticated && data.user) {
          setUser(data.user);
          setHasWorkout(Boolean(data.has_workout));
          setWorkoutId(data.workout_id || null);
        } else {
          setUser(null);
          setHasWorkout(Boolean(data.has_workout));
          setWorkoutId(data.workout_id || null);
        }
      }
    } catch (err) {
      console.error('Error checking auth:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    checkAuth();
  }, []);

  const login = async (email, password) => {
    try {
      const res = await fetch(apiUrl('/api/login'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ email, password }),
      });
      const data = await res.json();
      if (res.ok && data.success) {
        setUser(data.user);
        setHasWorkout(Boolean(data.user.has_workout));
        setWorkoutId(data.user.workout_id || null);
        return { success: true, user: data.user };
      }
      return { success: false, error: data.error || 'Login failed.' };
    } catch (err) {
      return { success: false, error: 'Network error. Please try again.' };
    }
  };

  const register = async (name, email, password, confirm_password) => {
    try {
      const res = await fetch(apiUrl('/api/register'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ name, email, password, confirm_password }),
      });
      const data = await res.json();
      if (res.ok && data.success) {
        setUser(data.user);
        return { success: true, user: data.user };
      }
      return { success: false, error: data.error || 'Registration failed.' };
    } catch (err) {
      return { success: false, error: 'Network error. Please try again.' };
    }
  };

  const logout = async () => {
    try {
      await fetch(apiUrl('/api/logout'), {
        method: 'POST',
        credentials: 'include',
      });
    } catch (err) {
      console.error('Error logging out:', err);
    } finally {
      setUser(null);
      setHasWorkout(false);
      setWorkoutId(null);
    }
  };

  const updateWorkout = (id) => {
    setWorkoutId(id);
    setHasWorkout(true);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        hasWorkout,
        workoutId,
        login,
        register,
        logout,
        checkAuth,
        updateWorkout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
