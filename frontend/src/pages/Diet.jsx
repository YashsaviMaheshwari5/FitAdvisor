import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import MealCard from '../components/MealCard';
import { apiUrl } from '../api';

export default function Diet() {
  const [dietData, setDietData] = useState(null);
  const [userResult, setUserResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [activeGoal, setActiveGoal] = useState('gain'); // 'loss' | 'gain' | 'general'
  const [dietType, setDietType] = useState('veg'); // 'veg' | 'non_veg'

  useEffect(() => {
    fetch(apiUrl('/api/diet'), { credentials: 'include' })
      .then((res) => {
        if (!res.ok) throw new Error('Could not load diet plan');
        return res.json();
      })
      .then((data) => {
        if (data.success && data.diet_data) {
          setDietData(data.diet_data);
          setUserResult(data.user_result);

          if (data.diet_data.current_goal === 'Weight Loss') {
            setActiveGoal('loss');
          } else if (data.diet_data.current_goal === 'General Fitness') {
            setActiveGoal('general');
          } else {
            setActiveGoal('gain');
          }

          if (data.user_result?.diet_preference === 'Non-Vegetarian') {
            setDietType('non_veg');
          } else {
            setDietType('veg');
          }
        } else {
          setError('Could not load diet blueprint.');
        }
      })
      .catch((err) => {
        setError(err.message || 'Error loading diet plan.');
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <main className="container" style={{ textAlign: 'center', padding: '100px 20px' }}>
        <div style={{ fontSize: '32px', marginBottom: '16px' }}>🥗</div>
        <h2>Loading your Gym Diet Plan...</h2>
        <p className="muted">Calculating evidence-based nutrition and meal schedules.</p>
      </main>
    );
  }

  if (error || !dietData) {
    return (
      <main className="container" style={{ textAlign: 'center', padding: '80px 20px' }}>
        <div style={{ fontSize: '42px', marginBottom: '16px' }}>🥗</div>
        <h2>Diet Plan Unavailable</h2>
        <p className="muted">{error || 'Unable to retrieve nutrition plans.'}</p>
        <Link to="/profile" className="btn">
          Create Fitness Profile &rarr;
        </Link>
      </main>
    );
  }

  const currentPlan =
    activeGoal === 'loss'
      ? dietData.weight_loss
      : activeGoal === 'general'
      ? dietData.general_fitness
      : dietData.muscle_gain;

  const currentMacros = currentPlan.macros;

  return (
    <main className="container">
      {/* Hero Infographic Header */}
      <section className="diet-poster-hero">
        <div className="diet-poster-title">
          <span className="poster-badge">EVIDENCE-BASED NUTRITION</span>
          <h1>
            GYM <span>DIET PLAN</span>
          </h1>
          <div className="poster-subtitle">
            <span className="barbell-icon">🏋️</span>
            <span>FOR FAT LOSS, MUSCLE GAIN &amp; GENERAL FITNESS</span>
            <span className="barbell-icon">🏋️</span>
          </div>
        </div>

        <div className="poster-ribbon">
          <span>EAT CLEAN</span>
          <span className="dot">&bull;</span>
          <span>TRAIN HARD</span>
          <span className="dot">&bull;</span>
          <span>STAY CONSISTENT</span>
        </div>

        {userResult && (
          <div className="user-diet-badge no-print">
            <span>
              👤 Personalized for <strong>{userResult.name}</strong>
            </span>
            <span className="badge-separator">|</span>
            <span>
              Goal: <strong>{userResult.goal}</strong>
            </span>
            <span className="badge-separator">|</span>
            <span>
              Diet: <strong>{userResult.diet_preference || 'Vegetarian'}</strong>
            </span>
            <span className="badge-separator">|</span>
            <span>
              Weight: <strong>{userResult.weight_kg} kg</strong>
            </span>
            <span className="badge-separator">|</span>
            <span>
              BMI:{' '}
              <strong>
                {userResult.bmi} ({userResult.bmi_label})
              </strong>
            </span>
          </div>
        )}
      </section>

      {/* Interactive Filter & Switcher Bar */}
      <section className="diet-controls-bar no-print">
        <div className="controls-group">
          <span className="control-label">GOAL FOCUS:</span>
          <div className="toggle-pills" role="tablist">
            <button
              type="button"
              className={`toggle-pill ${activeGoal === 'loss' ? 'active' : ''}`}
              onClick={() => setActiveGoal('loss')}
            >
              🔥 Fat Loss / Weight Loss
            </button>
            <button
              type="button"
              className={`toggle-pill ${activeGoal === 'gain' ? 'active' : ''}`}
              onClick={() => setActiveGoal('gain')}
            >
              💪 Muscle Gain / Hypertrophy
            </button>
            <button
              type="button"
              className={`toggle-pill ${activeGoal === 'general' ? 'active' : ''}`}
              onClick={() => setActiveGoal('general')}
            >
              ⚡ General Fitness &amp; Health
            </button>
          </div>
        </div>

        <div className="controls-group">
          <span className="control-label">DIET TYPE:</span>
          <div className="toggle-pills">
            <button
              type="button"
              className={`toggle-pill ${dietType === 'veg' ? 'active' : ''}`}
              onClick={() => setDietType('veg')}
            >
              🌱 Vegetarian (Paneer/Tofu/Daal)
            </button>
            <button
              type="button"
              className={`toggle-pill ${dietType === 'non_veg' ? 'active' : ''}`}
              onClick={() => setDietType('non_veg')}
            >
              🍗 Non-Vegetarian (Eggs/Chicken)
            </button>
          </div>
        </div>

        <div className="controls-actions">
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={() => window.print()}
          >
            🖨️ Print / Save Plan
          </button>
        </div>
      </section>

      {/* Target Macro Summary Dashboard */}
      <section className="macro-dashboard">
        <div className="macro-panel active">
          <div className="macro-banner">
            <div>
              <h3>{currentPlan.title}</h3>
              <p className="muted">{currentMacros.strategy}</p>
            </div>
          </div>
          <div className="macro-grid">
            <div className="macro-card">
              <span className="macro-icon">⚡</span>
              <span className="macro-label">DAILY CALORIES</span>
              <strong className="macro-val">{currentMacros.calories} kcal</strong>
              <span className="macro-sub">
                {activeGoal === 'loss'
                  ? 'Caloric Deficit'
                  : activeGoal === 'gain'
                  ? 'Lean Surplus'
                  : 'Maintenance Balance'}
              </span>
            </div>
            <div className="macro-card highlight-protein">
              <span className="macro-icon">🥩</span>
              <span className="macro-label">TARGET PROTEIN</span>
              <strong className="macro-val">{currentMacros.protein} g</strong>
              <span className="macro-sub">
                {activeGoal === 'loss'
                  ? 'Preserves Muscle'
                  : activeGoal === 'gain'
                  ? 'Anabolic Fuel'
                  : 'Optimal Vitality'}
              </span>
            </div>
            <div className="macro-card">
              <span className="macro-icon">
                {activeGoal === 'gain' ? '🍚' : '🌾'}
              </span>
              <span className="macro-label">
                {activeGoal === 'gain' ? 'COMPLEX CARBS' : 'CLEAN CARBS'}
              </span>
              <strong className="macro-val">{currentMacros.carbs} g</strong>
              <span className="macro-sub">
                {activeGoal === 'loss'
                  ? 'Low GI / Fiber'
                  : activeGoal === 'gain'
                  ? 'Glycogen Replenish'
                  : 'Sustained Energy'}
              </span>
            </div>
            <div className="macro-card">
              <span className="macro-icon">
                {activeGoal === 'gain' ? '🥜' : '🥑'}
              </span>
              <span className="macro-label">HEALTHY FATS</span>
              <strong className="macro-val">{currentMacros.fats} g</strong>
              <span className="macro-sub">
                {activeGoal === 'gain' ? 'Testosterone Support' : 'Hormone Balance'}
              </span>
            </div>
            <div className="macro-card">
              <span className="macro-icon">💧</span>
              <span className="macro-label">WATER INTAKE</span>
              <strong className="macro-val">
                {activeGoal === 'gain' ? '4.0+ Liters' : '3.5–4.0 Liters'}
              </strong>
              <span className="macro-sub">
                {activeGoal === 'gain' ? 'Cell Hydration' : 'Metabolic Flush'}
              </span>
            </div>
          </div>
        </div>
      </section>

      {/* Main Content Layout (Meals on left, Pro Tips & Avoid on right) */}
      <div className="diet-content-layout">
        {/* Left Side: Sequential Meal Schedule */}
        <div className="diet-meals-column">
          <div className="diet-plan-schedule active">
            <div className="plan-header-strip">
              <h2>
                {activeGoal === 'loss'
                  ? 'FAT LOSS & LEAN DEFINITION SCHEDULE'
                  : activeGoal === 'gain'
                  ? 'MUSCLE GAIN & HYPERTROPHY SCHEDULE'
                  : 'GENERAL FITNESS & LONGEVITY SCHEDULE'}
              </h2>
              <span className="plan-pill">
                {activeGoal === 'gain' ? '6 Anabolic Feedings' : '6 Balanced Feedings'}
              </span>
            </div>

            <div className="meals-timeline">
              {currentPlan.meals.map((meal, idx) => (
                <MealCard key={idx} meal={meal} dietType={dietType} />
              ))}
            </div>
          </div>
        </div>

        {/* Right Side: Avoid These & Pro Tips */}
        <div className="diet-sidebar-column">
          {/* AVOID THESE SECTION */}
          <div className="diet-sidebar-card avoid-card">
            <div className="sidebar-card-header avoid-header">
              <span className="header-icon">🚫</span>
              <h3>AVOID THESE</h3>
            </div>
            <div className="avoid-list">
              {dietData.avoid_list &&
                dietData.avoid_list.map((item, idx) => (
                  <div key={idx} className="avoid-item">
                    <div className="avoid-prohibition-icon">
                      <span className="avoid-emoji">{item.icon}</span>
                      <span className="prohibit-cross">⊘</span>
                    </div>
                    <div className="avoid-info">
                      <h4>{item.name}</h4>
                      <p>{item.reason}</p>
                    </div>
                  </div>
                ))}
            </div>
          </div>

          {/* PRO TIPS SECTION */}
          <div className="diet-sidebar-card tips-card">
            <div className="sidebar-card-header tips-header">
              <span className="header-icon">⭐</span>
              <h3>PRO TIPS</h3>
            </div>
            <div className="tips-list">
              {dietData.pro_tips &&
                dietData.pro_tips.map((tip, idx) => (
                  <div key={idx} className="tip-item">
                    <div className="tip-icon-box">{tip.icon}</div>
                    <div className="tip-info">
                      <h4>{tip.title}</h4>
                      <p>{tip.desc}</p>
                    </div>
                  </div>
                ))}
            </div>
          </div>

          {/* MOTIVATIONAL CARD */}
          <div className="diet-sidebar-card motivation-card">
            <div className="bicep-graphic">💪🏋️</div>
            <div className="motto-text">
              <span className="motto-small">NUTRITION GOLDEN RULE</span>
              <h2>
                YOUR DIET IS <span>80%</span> OF YOUR RESULTS
              </h2>
              <p>
                Workouts provide the training stimulus, but clean food provides the building blocks
                for transformation.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Bottom Motivation Ribbon */}
      <section className="diet-bottom-banner">
        <div className="banner-star">★</div>
        <h2>STAY CONSISTENT, RESULTS WILL FOLLOW!</h2>
        <div className="banner-star">★</div>
      </section>

      {/* Back to Training Blueprint Navigation */}
      <div className="diet-footer-actions no-print">
        <Link to="/profile" className="btn btn-secondary">
          &larr; Update Your Profile
        </Link>
        {userResult ? (
          <Link to="/workouts" className="btn">
            View Your Workout Split &rarr;
          </Link>
        ) : (
          <Link to="/profile" className="btn">
            Create Custom Workout Plan &rarr;
          </Link>
        )}
      </div>
    </main>
  );
}
