import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { apiUrl } from '../api';

const BODY_PARTS_CONFIG = [
  { name: 'Chest', image: '/images/exercise-push.png' },
  { name: 'Back', image: '/images/exercise-pull.png' },
  { name: 'Legs', image: '/images/exercise-legs.png' },
  { name: 'Shoulders', image: '/images/body-shoulders.png' },
  { name: 'Biceps', image: '/images/body-biceps.png' },
  { name: 'Triceps', image: '/images/body-triceps.png' },
  { name: 'Core', image: '/images/body-core.png' },
  { name: 'Glutes', image: '/images/body-glutes.png' },
];

const DAY_META = {
  1: {
    badge: '1 Day / Week',
    desc: '⚡ Full Body Express (Flexible / Weekend) — High-efficiency full-body routine targeting all primary muscle groups.',
  },
  2: {
    badge: '2 Days / Week',
    desc: '⏱️ Upper / Lower Split (Mon, Thu) — 72h recovery between sessions, perfect for busy lifestyles.',
  },
  3: {
    badge: '3 Days / Week',
    desc: '🔥 Classic Split (Mon, Wed, Fri) — Push / Pull / Legs with 48h rest for optimal hypertrophy and recovery.',
  },
  4: {
    badge: '4 Days / Week',
    desc: '💪 Upper / Lower / Push / Pull (Mon, Tue, Thu, Sat) — High training frequency with structured rest intervals.',
  },
  5: {
    badge: '5 Days / Week',
    desc: '🏆 Dedicated 5-Day Split (Mon–Fri) — Comprehensive muscle isolation and high weekly volume with weekends off.',
  },
  6: {
    badge: '6 Days / Week',
    desc: '⚡ Push / Pull / Legs × 2 (Mon–Sat) — Advanced athletic regimen with 6 intense sessions and Sunday active recovery.',
  },
  7: {
    badge: '7 Days / Week',
    desc: '🌟 Daily Fitness & Mobility (Mon–Sun) — Daily discipline focusing on strength, mobility, and cardiovascular health.',
  },
};

export default function Profile() {
  const { user, updateWorkout } = useAuth();
  const navigate = useNavigate();

  const [name, setName] = useState(user?.name || '');
  const [age, setAge] = useState('');
  const [heightCm, setHeightCm] = useState('');
  const [weightKg, setWeightKg] = useState('');
  const [goal, setGoal] = useState('Muscle Gain');
  const [level, setLevel] = useState('Beginner');
  const [trainingDays, setTrainingDays] = useState(3);
  const [equipment, setEquipment] = useState('Any');
  const [sessionVolume, setSessionVolume] = useState('Balanced');
  const [dietPreference, setDietPreference] = useState('Vegetarian');
  const [selectedBodyParts, setSelectedBodyParts] = useState(
    BODY_PARTS_CONFIG.map((b) => b.name)
  );

  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    // Fetch saved profile from API
    fetch(apiUrl('/api/profile'), { credentials: 'include' })
      .then((res) => res.json())
      .then((data) => {
        if (data.saved_profile) {
          const sp = data.saved_profile;
          if (sp.name) setName(sp.name);
          if (sp.age) setAge(sp.age);
          if (sp.height_cm) setHeightCm(sp.height_cm);
          if (sp.weight_kg) setWeightKg(sp.weight_kg);
          if (sp.goal) setGoal(sp.goal);
          if (sp.level) setLevel(sp.level);
          if (sp.training_days) setTrainingDays(sp.training_days);
          if (sp.equipment) setEquipment(sp.equipment);
          if (sp.session_volume) setSessionVolume(sp.session_volume);
          if (sp.diet_preference) setDietPreference(sp.diet_preference);
          if (Array.isArray(sp.body_parts) && sp.body_parts.length > 0) {
            setSelectedBodyParts(sp.body_parts);
          }
        } else if (user?.name) {
          setName(user.name);
        }
      })
      .catch((err) => console.error('Error loading saved profile:', err));
  }, [user]);

  const handleBodyPartToggle = (partName) => {
    if (selectedBodyParts.includes(partName)) {
      setSelectedBodyParts(selectedBodyParts.filter((p) => p !== partName));
    } else {
      setSelectedBodyParts([...selectedBodyParts, partName]);
    }
  };

  const handleSelectAllParts = () => {
    setSelectedBodyParts(BODY_PARTS_CONFIG.map((b) => b.name));
  };

  const handleClearAllParts = () => {
    setSelectedBodyParts([]);
  };

  const getCounterText = () => {
    const count = selectedBodyParts.length;
    const total = BODY_PARTS_CONFIG.length;
    if (count === total) {
      return `(All ${total} Selected — Full Body)`;
    }
    if (count === 0) {
      return '(0 Selected — Please choose at least 1)';
    }
    return `(${count} of ${total} Selected)`;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (!selectedBodyParts || selectedBodyParts.length === 0) {
      setError('Please select at least one target body part (or select All).');
      return;
    }

    setIsSubmitting(true);
    try {
      const res = await fetch(apiUrl('/api/profile'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({
          name,
          age: Number(age),
          height_cm: Number(heightCm),
          weight_kg: Number(weightKg),
          goal,
          level,
          training_days: Number(trainingDays),
          equipment,
          session_volume: sessionVolume,
          diet_preference: dietPreference,
          body_parts: selectedBodyParts,
        }),
      });

      const data = await res.json();
      setIsSubmitting(false);

      if (res.ok && data.success) {
        updateWorkout(data.workout_id);
        navigate('/workouts');
      } else {
        setError(data.error || 'Failed to generate recommendations. Please try again.');
      }
    } catch (err) {
      setIsSubmitting(false);
      setError('Network error connecting to the planner. Please try again.');
    }
  };

  return (
    <main className="container">
      <section className="profile-hero">
        <div className="profile-intro">
          <div className="eyebrow">ASSESSMENT &amp; CONFIGURATION</div>
          <h1>
            Tell Us About <span>Your Body &amp; Goals</span>
          </h1>
          <p className="profile-description">
            We calculate your exact Body Mass Index (BMI), configure a personalized 1–7 day
            workout frequency, and retrieve matching movements directly from our verified exercise
            database.
          </p>
        </div>
        <div className="profile-highlight">
          <div className="highlight-number">01</div>
          <div>
            <h3>Scientific Splits</h3>
            <p>Conservative, sustainable volume paired with targeted recovery days.</p>
          </div>
        </div>
      </section>

      {error && (
        <div className="alert" role="alert">
          {error}
        </div>
      )}

      <div className="panel">
        <div className="panel-heading">
          <h2>Your Details</h2>
          <p className="muted">
            Fill in your physical stats and choose your target body parts (All selected by default
            for a balanced full-body split).
          </p>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            <div className="form-field">
              <label htmlFor="name">Your Name</label>
              <input
                type="text"
                id="name"
                name="name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="e.g. Alex"
                required
              />
            </div>

            <div className="form-field">
              <label htmlFor="age">Age (years)</label>
              <input
                type="number"
                id="age"
                name="age"
                min="13"
                max="100"
                value={age}
                onChange={(e) => setAge(e.target.value)}
                placeholder="e.g. 25"
                required
              />
            </div>

            <div className="form-field">
              <label htmlFor="height_cm">Height (cm)</label>
              <input
                type="number"
                id="height_cm"
                name="height_cm"
                step="0.1"
                min="100"
                max="250"
                value={heightCm}
                onChange={(e) => setHeightCm(e.target.value)}
                placeholder="e.g. 175"
                required
              />
            </div>

            <div className="form-field">
              <label htmlFor="weight_kg">Weight (kg)</label>
              <input
                type="number"
                id="weight_kg"
                name="weight_kg"
                step="0.1"
                min="25"
                max="350"
                value={weightKg}
                onChange={(e) => setWeightKg(e.target.value)}
                placeholder="e.g. 70"
                required
              />
            </div>

            <div className="form-field">
              <label htmlFor="goal">Primary Goal</label>
              <select
                id="goal"
                name="goal"
                value={goal}
                onChange={(e) => setGoal(e.target.value)}
                required
              >
                <option value="Weight Loss">Weight Loss</option>
                <option value="Muscle Gain">Muscle Gain</option>
                <option value="General Fitness">General Fitness</option>
              </select>
            </div>

            <div className="form-field">
              <label htmlFor="level">Experience Level</label>
              <select
                id="level"
                name="level"
                value={level}
                onChange={(e) => setLevel(e.target.value)}
                required
              >
                <option value="Beginner">Beginner</option>
                <option value="Intermediate">Intermediate</option>
                <option value="Expert">Expert</option>
              </select>
            </div>

            {/* 1–7 Day Selector */}
            <div className="form-field full-width-field" style={{ gridColumn: '1 / -1' }}>
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  flexWrap: 'wrap',
                  gap: '8px',
                  marginBottom: '8px',
                }}
              >
                <label style={{ marginBottom: 0 }}>
                  Weekly Training Frequency{' '}
                  <span style={{ color: 'var(--accent)', fontWeight: 700 }}>(1–7 Days)</span>
                </label>
                <span
                  style={{
                    fontSize: '13px',
                    color: 'var(--accent)',
                    fontWeight: 700,
                  }}
                >
                  {trainingDays} {trainingDays === 1 ? 'Day' : 'Days'} / Week Selected
                </span>
              </div>
              <div className="day-selector-container">
                <div className="day-pills">
                  {[1, 2, 3, 4, 5, 6, 7].map((num) => (
                    <label
                      key={num}
                      className={`day-pill ${trainingDays === num ? 'active' : ''}`}
                      data-days={num}
                      onClick={() => setTrainingDays(num)}
                    >
                      <input
                        type="radio"
                        name="training_days"
                        value={num}
                        checked={trainingDays === num}
                        onChange={() => setTrainingDays(num)}
                        className="day-radio"
                      />
                      <span className="day-num">{num}</span>
                      <span className="day-label">{num === 1 ? 'Day' : 'Days'}</span>
                    </label>
                  ))}
                </div>
                <div className="day-schedule-preview" id="day-schedule-preview">
                  <span className="badge" id="day-preview-badge">
                    {DAY_META[trainingDays]?.badge}
                  </span>
                  <span className="desc" id="day-preview-desc">
                    {DAY_META[trainingDays]?.desc}
                  </span>
                </div>
              </div>
            </div>

            <div className="form-field">
              <label htmlFor="equipment">Equipment Available</label>
              <select
                id="equipment"
                name="equipment"
                value={equipment}
                onChange={(e) => setEquipment(e.target.value)}
                required
              >
                <option value="Any">Any / Full Gym</option>
                <option value="Bodyweight">Bodyweight Only</option>
                <option value="Dumbbell">Dumbbells</option>
                <option value="Barbell">Barbell</option>
                <option value="Cable">Cable</option>
                <option value="Machine">Machine</option>
              </select>
            </div>

            <div className="form-field">
              <label htmlFor="session_volume">Exercise Volume Allocation</label>
              <select
                id="session_volume"
                name="session_volume"
                value={sessionVolume}
                onChange={(e) => setSessionVolume(e.target.value)}
              >
                <option value="Balanced">
                  Balanced (4–5 exercises, managed by muscle size)
                </option>
                <option value="High Volume">
                  High Volume (5–6 exercises, intense hypertrophy)
                </option>
                <option value="Express">Express (3–4 exercises, time-efficient)</option>
              </select>
            </div>

            <div className="form-field">
              <label htmlFor="diet_preference">Diet Preference</label>
              <select
                id="diet_preference"
                name="diet_preference"
                value={dietPreference}
                onChange={(e) => setDietPreference(e.target.value)}
              >
                <option value="Vegetarian">🌱 Vegetarian (Paneer, Tofu, Daal, Soya)</option>
                <option value="Non-Vegetarian">🍗 Non-Vegetarian (Eggs, Chicken, Fish)</option>
              </select>
            </div>
          </div>

          {/* Target Body Parts Grid */}
          <fieldset className="body-part-field" style={{ marginTop: '30px' }}>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                flexWrap: 'wrap',
                gap: '10px',
                marginBottom: '8px',
              }}
            >
              <legend style={{ marginBottom: 0 }}>
                Target Body Parts{' '}
                <small
                  className="muted"
                  id="body-parts-counter"
                  style={{
                    color: 'var(--accent)',
                    fontWeight: 700,
                    marginLeft: '6px',
                  }}
                >
                  {getCounterText()}
                </small>
              </legend>
              <div style={{ display: 'flex', gap: '8px' }}>
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  onClick={handleSelectAllParts}
                  style={{ padding: '4px 12px', fontSize: '12px' }}
                >
                  Select All
                </button>
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  onClick={handleClearAllParts}
                  style={{ padding: '4px 12px', fontSize: '12px' }}
                >
                  Clear Selection
                </button>
              </div>
            </div>
            <p style={{ fontSize: '12px', color: 'var(--muted)', margin: '0 0 16px' }}>
              💡 <strong>Smart Muscle Volume Allocation:</strong> Major muscles (Legs, Back,
              Chest) receive 3–4 exercises, while supporting muscles (Biceps, Triceps, Core) receive
              1–2 exercises for balanced recovery.
            </p>
            <div className="check-grid">
              {BODY_PARTS_CONFIG.map(({ name: part, image }) => {
                const isChecked = selectedBodyParts.includes(part);
                return (
                  <label key={part} className="check-option">
                    <input
                      type="checkbox"
                      name="body_parts"
                      value={part}
                      checked={isChecked}
                      onChange={() => handleBodyPartToggle(part)}
                    />
                    <img src={image} alt={part} />
                    <span>{part}</span>
                  </label>
                );
              })}
            </div>
          </fieldset>

          <div className="form-actions">
            <button
              type="submit"
              className="btn"
              disabled={isSubmitting}
              style={{
                cursor: isSubmitting ? 'not-allowed' : 'pointer',
                opacity: isSubmitting ? 0.7 : 1,
              }}
            >
              {isSubmitting ? 'Generating Plan...' : 'Generate My Plan →'}
            </button>
            <Link to="/" className="btn btn-secondary">
              Cancel
            </Link>
          </div>
        </form>
      </div>
    </main>
  );
}
