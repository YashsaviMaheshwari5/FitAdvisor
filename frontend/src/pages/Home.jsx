import React from 'react';
import { Link } from 'react-router-dom';

export default function Home() {
  return (
    <main className="container">
      <section className="hero">
        <div className="hero-content">
          <div className="eyebrow">INTELLIGENT FITNESS COACHING</div>
          <h1>
            Personalized Training <span>Engineered For You</span>
          </h1>
          <p className="hero-description">
            Get an evidence-based workout split matched to your BMI, goals, available equipment,
            and target muscle groups with real-time AI coaching tips.
          </p>
          <div className="hero-actions">
            <Link to="/profile" className="btn">
              Create Your Plan &rarr;
            </Link>
            <a href="#features" className="btn btn-secondary">
              Explore Features
            </a>
          </div>
          <div className="hero-note">
            <span>✓ BMI-Aware Splits</span>
            <span>✓ Over 600+ Exercises</span>
            <span>✓ AI Coach Guidance</span>
          </div>
        </div>

        <div className="hero-visual">
          <div className="fitness-card">
            <div className="fitness-icon">⚡</div>
            <h2>FitAdvisor Plan</h2>
            <p className="card-description">
              Structured 1 to 7-day workout splits with science-backed progression.
            </p>
            <div className="progress-item">
              <span>Targeted Body Parts</span>
              <span className="progress-check">Custom or All 8 (Full Body)</span>
            </div>
            <div className="progress-item">
              <span>Experience Level</span>
              <span className="progress-check">Beginner to Expert</span>
            </div>
            <div className="progress-item">
              <span>AI Coaching Tips</span>
              <span className="progress-check">OpenRouter Powered</span>
            </div>
            <Link to="/profile" className="card-link">
              Start Assessment &rarr;
            </Link>
          </div>
        </div>
      </section>

      <section id="features" className="features-section">
        <div className="section-heading">
          <div className="eyebrow">WHAT WE DELIVER</div>
          <h2>
            Everything You Need to <span>Succeed</span>
          </h2>
          <p>
            FitAdvisor merges curated exercise science with generative AI for clear, actionable
            plans.
          </p>
        </div>
        <div className="feature-grid">
          <div className="feature-card">
            <div className="feature-icon">📊</div>
            <h3>BMI & Health Guidance</h3>
            <p>
              Calculate your BMI automatically with tailored advice designed for your metabolic
              profile.
            </p>
          </div>
          <div className="feature-card">
            <div className="feature-icon">🏋️‍♂️</div>
            <h3>Curated Exercise Library</h3>
            <p>
              Access hundreds of verified movements with form cues, targeted muscle groups, and
              equipment options.
            </p>
          </div>
          <div className="feature-card">
            <div className="feature-icon">🤖</div>
            <h3>AI Coach Insights</h3>
            <p>
              Receive concise, goal-specific tips powered by state-of-the-art AI models for safer
              progression.
            </p>
          </div>
          <div className="feature-card">
            <div className="feature-icon">🥗</div>
            <h3>Gym Diet Plans</h3>
            <p>
              Evidence-based 6-meal nutritional schedules tailored for Fat Loss &amp; Muscle Gain
              with macro breakdowns.
            </p>
          </div>
        </div>
      </section>

      <section id="how-it-works" className="how-section">
        <div className="section-heading">
          <div className="eyebrow">HOW IT WORKS</div>
          <h2>
            Three Steps to Your <span>Custom Plan</span>
          </h2>
          <p>Quick assessment, tailored programming, and smart tracking.</p>
        </div>
        <div className="steps-grid">
          <div className="step-item">
            <span className="step-number">STEP 01</span>
            <h3>Tell Us About Yourself</h3>
            <p>
              Input your age, height, weight, fitness goal, and preferred training schedule.
            </p>
          </div>
          <div className="step-item">
            <span className="step-number">STEP 02</span>
            <h3>Select Muscle Focus</h3>
            <p>
              Pick the body parts you want to prioritize and what equipment you have access to.
            </p>
          </div>
          <div className="step-item">
            <span className="step-number">STEP 03</span>
            <h3>Get Your Schedule</h3>
            <p>
              Instantly receive your custom weekly workout schedule, sets, reps, and AI coaching
              notes.
            </p>
          </div>
        </div>
      </section>

      <section className="cta-section">
        <div>
          <h2>Ready to Start Your Journey?</h2>
          <p>Generate your custom fitness recommendation and weekly split today.</p>
        </div>
        <Link to="/profile" className="btn">
          Get Started Now &rarr;
        </Link>
      </section>
    </main>
  );
}
