import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import ExerciseCard from '../components/ExerciseCard';
import ScheduleCard from '../components/ScheduleCard';
import { apiUrl } from '../api';

export default function Workouts() {
  const [workout, setWorkout] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [activeFilter, setActiveFilter] = useState('all'); // 'all' or day index like 'day-block-1'
  const navigate = useNavigate();

  useEffect(() => {
    fetch(apiUrl('/api/workouts'), { credentials: 'include' })
      .then((res) => {
        if (!res.ok) {
          throw new Error('No workout plan found.');
        }
        return res.json();
      })
      .then((data) => {
        if (data.success && data.workout) {
          setWorkout(data.workout);
        } else {
          setError(data.error || 'No workout found.');
        }
      })
      .catch((err) => {
        setError(err.message || 'Error loading workout plan.');
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  const handleJumpToDay = (dayIndex) => {
    setActiveFilter('all');
    setTimeout(() => {
      const elem = document.getElementById(`day-block-${dayIndex}`);
      if (elem) {
        elem.scrollIntoView({ behavior: 'smooth' });
      }
    }, 50);
  };

  if (loading) {
    return (
      <main className="container" style={{ textAlign: 'center', padding: '100px 20px' }}>
        <div style={{ fontSize: '32px', marginBottom: '16px' }}>⚡</div>
        <h2>Loading your customized workout plan...</h2>
        <p className="muted">Retrieving your blueprint from MongoDB.</p>
      </main>
    );
  }

  if (error || !workout) {
    return (
      <main className="container" style={{ textAlign: 'center', padding: '80px 20px' }}>
        <div style={{ fontSize: '42px', marginBottom: '16px' }}>🏋️</div>
        <h2>No Workout Plan Found</h2>
        <p className="muted" style={{ maxWidth: '500px', margin: '0 auto 24px' }}>
          {error || 'You have not generated a workout plan yet. Complete our quick assessment to get a science-backed routine.'}
        </p>
        <Link to="/profile" className="btn">
          Create Workout Plan &rarr;
        </Link>
      </main>
    );
  }

  const weeklyPlan = workout.weekly_plan || [];

  return (
    <main className="container">
      <section className="workouts-hero">
        <div className="eyebrow">CUSTOM TRAINING BLUEPRINT</div>
        <h1>
          Workout Plan For <span>{workout.name}</span>
        </h1>
        <p className="workouts-intro">
          Here is your customized {workout.training_days}-day split designed for your goal of{' '}
          <strong>{workout.goal}</strong>. Rest at least 24 hours between sessions for maximum
          recovery and adaptation.
        </p>
        <div className="workout-actions">
          <a href="#weekly-schedule" className="btn">
            View Weekly Split &darr;
          </a>
          <Link
            to="/diet"
            className="btn"
            style={{ background: '#fbbf24', color: '#0b1220', fontWeight: 700 }}
          >
            🥗 View Gym Diet Plan &rarr;
          </Link>
          <a href="#exercises-list" className="btn btn-secondary">
            Exercise Library
          </a>
        </div>
      </section>

      <section className="workout-overview">
        <div className="overview-item">
          <span className="overview-label">TRAINEE</span>
          <strong>
            {workout.name} ({workout.age} yrs)
          </strong>
        </div>
        <div className="overview-item">
          <span className="overview-label">GOAL &amp; LEVEL</span>
          <strong>
            {workout.goal} &bull; {workout.level}
          </strong>
        </div>
        <div className="overview-item">
          <span className="overview-label">BMI SCORE</span>
          <strong>
            {workout.bmi} ({workout.bmi_label})
          </strong>
        </div>
        <div className="overview-item">
          <span className="overview-label">FREQUENCY</span>
          <strong>{workout.training_days} Days / Week</strong>
        </div>
      </section>

      {/* BMI & Health Guidance Card */}
      <section className="guidance-card">
        <div className="eyebrow">BMI GUIDANCE &amp; STRATEGY</div>
        <h2>
          {workout.bmi_label} (BMI: {workout.bmi})
        </h2>
        <p>{workout.bmi_advice}</p>

        {workout.ai_tip && (
          <div className="grok-tip">
            <div className="eyebrow" style={{ color: 'var(--accent)' }}>
              🤖 AI COACH ADVICE
            </div>
            <p>
              <em>"{workout.ai_tip}"</em>
            </p>
          </div>
        )}

        <div
          style={{
            marginTop: '20px',
            padding: '14px 18px',
            background: 'rgba(251, 191, 36, 0.1)',
            border: '1px solid rgba(251, 191, 36, 0.3)',
            borderRadius: '10px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: '12px',
          }}
        >
          <div>
            <strong style={{ color: '#fbbf24' }}>🥗 Personalized Gym Diet Plan Ready</strong>
            <p style={{ margin: 0, fontSize: '13px', color: 'var(--muted)' }}>
              Follow our 6-meal timing blueprint tailored for {workout.goal} (High Protein, Macro
              Targets &amp; Pro Tips).
            </p>
          </div>
          <Link
            to="/diet"
            className="btn btn-sm"
            style={{ background: '#fbbf24', color: '#0b1220', fontWeight: 700 }}
          >
            Open Diet Plan &rarr;
          </Link>
        </div>
      </section>

      {/* Weekly Plan */}
      <section
        id="weekly-schedule"
        className="workout-list-section"
        style={{ marginBottom: '55px' }}
      >
        <div className="section-heading">
          <div className="eyebrow">SPLIT ARCHITECTURE</div>
          <h2>Your Weekly Schedule ({workout.training_days}-Day Split)</h2>
          <p>Structured sessions ensuring balanced push, pull, leg, and core volume.</p>
        </div>

        <div className="weekly-grid">
          {weeklyPlan.map((day, idx) => (
            <ScheduleCard
              key={idx}
              day={day}
              index={idx}
              onJumpToDay={handleJumpToDay}
            />
          ))}
        </div>
      </section>

      {/* Day-Wise Exercises Breakdown */}
      <section id="exercises-list" className="workout-list-section">
        <div className="section-heading">
          <div className="eyebrow">DAY-BY-DAY MOVEMENTS</div>
          <h2>Day-Wise Exercise Breakdown &amp; Technique Guides</h2>
          <p>Form tutorials, set-rep targets, and mechanics tailored specifically for each training day.</p>
        </div>

        {/* Day Filter Tabs */}
        <div className="day-filter-bar" role="tablist" aria-label="Filter exercises by day">
          <button
            type="button"
            className={`day-filter-btn ${activeFilter === 'all' ? 'active' : ''}`}
            onClick={() => setActiveFilter('all')}
          >
            All Days ({weeklyPlan.length} Days)
          </button>
          {weeklyPlan.map((day, idx) => {
            const filterKey = `day-block-${idx + 1}`;
            return (
              <button
                key={idx}
                type="button"
                className={`day-filter-btn ${activeFilter === filterKey ? 'active' : ''}`}
                onClick={() => setActiveFilter(filterKey)}
              >
                {day.day} ({day.focus})
              </button>
            );
          })}
        </div>

        <div className="day-wise-container">
          {weeklyPlan.map((day, idx) => {
            const dayId = `day-block-${idx + 1}`;
            const isVisible = activeFilter === 'all' || activeFilter === dayId;
            return (
              <div
                key={idx}
                className="day-workout-block"
                id={dayId}
                style={{ display: isVisible ? 'block' : 'none' }}
              >
                <div className="day-block-header">
                  <div className="day-block-title-box">
                    <span className="day-badge">{day.day}</span>
                    <h2>Focus: {day.focus}</h2>
                    {day.part_counts && (
                      <div
                        style={{
                          display: 'flex',
                          gap: '6px',
                          flexWrap: 'wrap',
                          width: '100%',
                          marginTop: '4px',
                        }}
                      >
                        {Object.entries(day.part_counts).map(([part, count]) => (
                          <span
                            key={part}
                            className="badge badge-blue"
                            style={{ fontSize: '11px', padding: '2px 8px' }}
                          >
                            {part}: {count} {count === 1 ? 'exercise' : 'exercises'}
                          </span>
                        ))}
                        <span
                          className="badge"
                          style={{ fontSize: '11px', padding: '2px 8px' }}
                        >
                          Total: {day.exercises?.length || 0} Movements
                        </span>
                      </div>
                    )}
                  </div>
                  <div className="day-block-meta-box">
                    <span className="prescription-tag">📋 {day.prescription}</span>
                  </div>
                </div>

                <div className="workout-list">
                  {day.exercises &&
                    day.exercises.map((exercise, exIdx) => (
                      <ExerciseCard
                        key={exIdx}
                        exercise={exercise}
                        index={exIdx}
                      />
                    ))}
                </div>
              </div>
            );
          })}
        </div>
      </section>

      <div className="workout-note">
        <h3>Training Safety Note</h3>
        <p>
          Always perform a 5–10 minute dynamic warm-up before lifting and stay well hydrated.
          Stop immediately if you experience sharp or unusual joint discomfort.
        </p>
      </div>
    </main>
  );
}
