# FitAdvisor — AI-Powered Smart Fitness & Nutrition Platform

An intelligent, evidence-based fitness application engineered with **Flask**, **MongoDB**, and modern responsive CSS. FitAdvisor dynamically crafts custom **1-to-7 day workout splits** and a comprehensive **6-meal Gym Diet Plan** based on user biometrics, goals, and training frequency.

---

## 📁 Project Architecture

The codebase is organized into clean, decoupled **frontend** and **backend** directories:

```text
ai-fitness-advisor/
├── backend/
│   ├── app.py                  # Core Flask application, routing & session handlers
│   ├── database.py             # MongoDB persistence engine, auth & collection indexes
│   ├── recommendation.py       # Synergistic 1–7 day split & exercise selector
│   ├── nutrition.py            # Gym diet engine (6-meal blueprints, macros, avoid lists)
│   ├── planner.py              # BMI math & clinical health guidelines
│   ├── ai_coach.py             # AI coaching tips (Grok / OpenRouter / Rule-based)
│   ├── exercise_images.py      # Exercise image resolver
│   ├── exercise_videos.py      # YouTube technique video resolver
│   ├── config.py               # Environment configuration loader
│   ├── seed_database.py        # MongoDB exercise collection seeder
│   ├── youtube_cache.json      # Video ID local cache
│   └── data/
│       └── exercises_train.csv # 600+ exercise dataset
├── frontend/
│   ├── templates/              # Jinja2 HTML templates
│   │   ├── index.html          # Landing page
│   │   ├── profile.html        # 1–7 day assessment & muscle group selector
│   │   ├── workouts.html       # Weekly schedule & exercise cards
│   │   ├── diet.html           # 6-meal daily gym diet plan
│   │   ├── login.html          # Split-screen user login
│   │   └── register.html       # Member registration
│   └── static/
│       ├── style.css           # Dark navy design system & responsive styling
│       └── images/             # Body part & exercise category illustrations
├── run.py                      # Root launcher script
├── requirements.txt            # Python dependencies
├── .env.example                # Environment configuration template
├── .gitignore                  # Git untracked files & secrets
└── README.md                   # Project documentation
```

---

## ⚡ Features

- **Decoupled Architecture:** Clean separation of concerns between `frontend/` (templates, assets) and `backend/` (models, services, APIs).
- **MongoDB Authentication:** User registration (`/register`), secure password hashing (`scrypt`), and login (`/login`) with persistent session management.
- **Adaptive 1–7 Day Splits:** Interactive day selector generating anatomically synergistic splits with zero muscle group duplication on adjacent days.
- **Gym Diet Plan (`/diet`):** 6-meal daily nutrition timeline matching Fat Loss, Muscle Gain, or General Fitness, with Vegetarian (default) and Non-Vegetarian options.
- **Technique Videos & Form Guides:** Verified YouTube video links for exercises.
- **AI Coach Tips:** Personalized guidance tailored to trainee biometrics and volume.

---

## 🚀 Quickstart & Setup

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env`:
```powershell
cp .env.example .env
```
Ensure your MongoDB instance is running (Local `mongodb://127.0.0.1:27017/` or MongoDB Atlas URI).

### 3. Launch the Application
Run from the root directory:
```powershell
python run.py
```
Or run directly from the backend folder:
```powershell
python backend/app.py
```

Open your browser at `http://127.0.0.1:5000`.
