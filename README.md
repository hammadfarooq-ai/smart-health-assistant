# AI-Powered Smart Health Assistant

A web application that helps users get preliminary, evidence-based guidance from symptom descriptions (text or voice). It suggests likely conditions, triage level, specialist recommendation, and explainable results via SHAP/LIME—with a full English/Urdu UI and RTL support.

**Safety:** This assistant offers preliminary guidance only and is not a medical diagnosis. A disclaimer appears on every screen. Users should always consult qualified healthcare professionals for clinical decisions.

---

## Features

### User Roles
- **Guest:** Submit symptoms, view results, read basic tips.
- **Registered (Patient):** Guest features plus saved history, language preference, and PDF export.
- **Admin/Clinician:** Manage knowledge base (symptom synonyms, condition–specialist mapping, self-care templates), view anonymized analytics, version content.

### Core Use Cases
- **UC-01 – Submit symptoms (text):** Free-text description + optional metadata (age, sex, duration, severity 1–5, risk flags). NLP → symptom extraction → ML classifier → top-k conditions, triage (self-care / see GP / urgent care), specialist.
- **UC-02 – Submit symptoms (voice):** Record audio (8–15 s) → speech-to-text → same pipeline as text.
- **UC-03 – Personalized guidance:** Rule-augmented post-processing (e.g. fever + age &lt; 5 → pediatrician). Next steps, home-care tips, red-flag warnings, when to seek care.
- **UC-04 – Explainability:** SHAP/LIME on the model output; top contributing symptoms/phrases and short rationale.
- **UC-05 – Multilingual UI:** English and Urdu with RTL support (i18next).
- **UC-06 – History & export:** Saved queries and results; export last N as PDF with disclaimer and timestamp; delete history (GDPR-style).
- **UC-07 – Admin knowledge base:** Add/edit symptom synonyms, condition→specialist mapping, self-care templates; versioned content.
- **UC-08 – Feedback:** 1–5 helpfulness rating and optional free-text feedback, stored for monitoring.

---

## Tech Stack

| Layer        | Technologies |
|-------------|---------------|
| **Backend** | Python 3.11+, FastAPI, SQLAlchemy (async), JWT (PyJWT), bcrypt, SlowAPI (rate limiting) |
| **ML/NLP**  | scikit-learn, NLTK, TF-IDF, Random Forest, SHAP, optional: Whisper / SpeechRecognition |
| **Frontend**| React 18, Vite, Tailwind CSS, React Router, i18next, Chart.js (explainability) |
| **Data**    | SQLite (dev) / PostgreSQL (prod), CSV symptom–condition + synonym datasets |

---

## Project Structure

```
FYP/
├── backend/
│   ├── api/           # Auth, symptoms, voice, history, feedback, admin
│   ├── models/        # User, SymptomHistory, Feedback, KB tables
│   ├── schemas/       # Pydantic request/response
│   ├── services/      # Symptom analysis (ML pipeline wrapper)
│   ├── utils/         # PII redaction, safety (emergency keywords)
│   ├── config.py
│   ├── database.py
│   ├── auth.py
│   ├── limiter.py
│   └── main.py
├── ml/
│   ├── preprocess.py  # Tokenization, synonyms, symptom bag
│   ├── train_model.py # Train TF-IDF + RF, save pipeline
│   ├── predict.py     # Top-k conditions, triage, specialist, guidance
│   └── explain.py     # SHAP explainability
├── data/
│   ├── symptom_condition_data.csv
│   └── symptom_synonyms.csv
├── ml_models/         # Created by training (symptom_pipeline.pkl, condition_meta.json)
├── frontend/
│   ├── src/
│   │   ├── api/       # API client
│   │   ├── components/ # Layout, disclaimer
│   │   ├── hooks/     # useAuth
│   │   ├── locales/   # en.json, ur.json
│   │   └── pages/     # Home, Result, History, Login, Register, Admin, Terms, Privacy
│   ├── index.html
│   └── package.json
├── scripts/
│   ├── train_model.py
│   ├── run_backend.py
│   └── create_admin.py
├── requirements.txt
└── README.md
```

---

## Setup & Run

### 1. Clone and install backend

```bash
cd d:\Projects\FYP
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Train the ML model (required before first use)

From project root:

```bash
python -m ml.train_model
```

This creates `ml_models/symptom_pipeline.pkl` and `ml_models/condition_meta.json`. Without this, the analyze endpoint returns a message asking you to run the command.

### 3. Create an admin user (optional)

```bash
python scripts/create_admin.py
```

Enter email and password when prompted. Use this to log in and access the Admin panel.

### 4. Start the backend

From project root:

```bash
python scripts/run_backend.py
```

Or:

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

API: `http://127.0.0.1:8000` — docs at `http://127.0.0.1:8000/docs`.

### 5. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

App: `http://localhost:5173`. The Vite dev server proxies `/api` to the backend.

---

## API Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register (email, password) |
| POST | `/api/auth/login` | Login → JWT + user |
| POST | `/api/symptoms/analyze` | Analyze symptoms (JSON body); rate-limited |
| POST | `/api/voice/analyze` | Upload audio → transcribe → analyze |
| GET | `/api/history` | List history (auth) |
| DELETE | `/api/history/{id}` | Delete entry (auth) |
| POST | `/api/history/export` | Export selected history as PDF (auth) |
| POST | `/api/feedback` | Submit 1–5 rating + optional comment |
| GET/POST | `/api/admin/*` | KB and analytics (admin only) |

---

## Security & Privacy

- User IDs are hashed before storage.
- PII (names, phone, address) is detected and blocked in symptom text.
- Self-harm / crisis keywords trigger an emergency resources message.
- Raw audio is not stored; only transcriptions if the flow stores them.
- Role-based access: Admin routes require admin role.
- Terms and Privacy pages are linked in the footer; medical disclaimer on every screen.

---

## License

This project is for educational/demo use. Not intended as a replacement for professional medical advice, diagnosis, or treatment.
