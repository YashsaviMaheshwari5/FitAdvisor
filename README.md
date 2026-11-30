# FitAdvisor — AI-Powered Smart Fitness & Nutrition Platform

An intelligent, evidence-based fitness application engineered with a **React + Vite** frontend, **Flask REST API** backend, **MongoDB** database, and modern responsive design system. FitAdvisor dynamically crafts custom **1-to-7 day workout splits** and a comprehensive **6-meal Gym Diet Plan** based on user biometrics, goals, and training frequency.

---

## 📁 Project Architecture

The codebase is organized into decoupled **frontend** (React + Vite) and **backend** (Flask REST API & Python engine) directories:

```text
ai-fitness-advisor/
├── backend/
│   ├── app.py                  # Core Flask REST API & CORS endpoints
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
│   ├── public/                 # Static illustrations & exercise assets
│   ├── src/
│   │   ├── components/         # Reusable React components (Navbar, Footer, ExerciseCard, ScheduleCard, MealCard)
│   │   ├── pages/              # React pages (Home, Login, Register, Profile, Workouts, Diet)
│   │   ├── context/            # AuthContext (user state, login, register, logout, session sync)
│   │   ├── styles/             # Dark navy design system & responsive CSS
│   │   ├── App.jsx             # React router & page body class manager
│   │   └── main.jsx            # React root entry point
│   ├── package.json            # React, Vite, React Router dependencies
│   ├── vite.config.js          # Vite config with backend proxy
│   └── index.html              # Vite HTML template
├── run.py                      # Root backend runner script
├── requirements.txt            # Python dependencies (Flask, flask-cors, pymongo, pandas)
├── .env.example                # Environment configuration template
├── .gitignore                  # Git untracked files, node_modules & secrets
└── README.md                   # Project documentation
```

---

## ⚡ Features

- **Full React + Vite Frontend:** Modern component-based React architecture with hooks (`useState`, `useEffect`, `useContext`), zero loss of the original dark navy design aesthetic, and full responsiveness.
- **Decoupled Architecture:** Clean separation of concerns between `frontend/` (React UI) and `backend/` (Flask REST API, MongoDB engine).
- **MongoDB Authentication:** User registration (`/api/register`), password hashing (`scrypt`), and login (`/api/login`) with persistent session management.
- **Adaptive 1–7 Day Splits:** Interactive day selector with live schedule previews, generating anatomically synergistic splits with zero muscle group duplication on adjacent days.
- **Gym Diet Plan (`/diet`):** 6-meal daily nutrition timeline matching Fat Loss, Muscle Gain, or General Fitness, with Vegetarian (default) and Non-Vegetarian options.
- **Technique Videos & Form Guides:** Verified YouTube video embeds and previews for exercises.
- **AI Coach Tips:** Personalized guidance tailored to trainee biometrics and volume.

---

## 🚀 Quickstart & Setup

### 1. Backend Setup (Flask & MongoDB)
```powershell
# Install Python dependencies
pip install -r requirements.txt

# Launch Flask backend on port 5000
python run.py
```
Backend runs at `http://127.0.0.1:5000`.

### 2. Frontend Setup (React with Vite)
In a second terminal window:
```powershell
cd frontend

# Install npm dependencies
npm install

# Start Vite React development server
npm run dev
```
Open your browser at `http://localhost:5173`. Requests to `/api` and `/static` are automatically proxied to the Flask backend on port 5000.
