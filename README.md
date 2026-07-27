# European Elderly Depression Risk Screening System

An AI-assisted **wellbeing screening prototype** for European elderly users (65+). The system conducts gentle conversations, processes spoken responses, and generates explainable risk indicators for caregiver review.

> **Important:** This tool provides screening indicators only — it does **not** diagnose depression or any medical condition. Human caregivers and healthcare professionals must remain involved in all care decisions.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│  Frontend (React)                                       │
│  ├── Conversation UI (elderly-friendly, voice + text)   │
│  └── Caregiver Risk Dashboard                           │
└──────────────────────┬──────────────────────────────────┘
                       │ REST API
┌──────────────────────▼──────────────────────────────────┐
│  Backend (FastAPI)                                      │
│  ├── Speech processing   → Whisper STT                  │
│  ├── Conversation module → GPT-4o mini                  │
│  └── Risk analysis       → GPT-4o mini (structured JSON)│
└─────────────────────────────────────────────────────────┘
```

## Backend layout

```
backend/app/
├── api/              # HTTP routes
├── schemas/          # Pydantic models
├── conversation/     # Chat flow, prompts, step memory
├── risk/             # Screening analysis & scoring
├── speech/           # Audio preprocessing & Whisper STT
├── llm/              # Shared LLM clients (HF, OpenRouter)
└── storage/          # Session store (in-memory)
```

## Modules

| Module | Location | Purpose |
|--------|----------|---------|
| Frontend | `frontend/` | Elderly conversation UI + caregiver dashboard |
| Backend API | `backend/app/api/` | REST endpoints |
| Conversation | `backend/app/conversation/` | Screening dialogue & step flow |
| Risk analysis | `backend/app/risk/` | Explainable screening indicators |
| Speech | `backend/app/speech/` | Audio → text via Whisper |
| LLM | `backend/app/llm/` | Chat completion routing |
| Storage | `backend/app/storage/` | Session & message store |

## Quick start

### 1. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env        # Add your OpenRouter API key
uvicorn app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## AI provider (OpenRouter)

The backend uses [OpenRouter](https://openrouter.ai/) by default. Add your key from https://openrouter.ai/keys to `backend/.env`:

```
OPENAI_API_KEY=sk-or-v1-...
USE_OPENROUTER=true
```

Keys starting with `sk-or-v1` are auto-detected. Models are routed as `openai/gpt-4o-mini` and `openai/whisper-large-v3`.

## Demo mode

The system runs without an API key in **demo mode**:
- Conversation uses pre-written empathetic replies
- Speech transcription returns a sample phrase
- Risk analysis uses keyword-based heuristics

Add a valid OpenRouter key to `backend/.env` for full GPT-4o mini + Whisper integration.

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/conversation/start` | Start a new screening session |
| POST | `/api/v1/conversation/turn` | Send a user message, get AI reply |
| POST | `/api/v1/speech/transcribe` | Upload audio, get transcription |
| POST | `/api/v1/risk/analyse` | Generate risk screening report |
| GET | `/api/v1/risk/{session_id}` | Retrieve existing report |
| GET | `/api/v1/sessions` | List sessions (caregiver dashboard) |

## Design principles

- **Screening, not diagnosis** — all outputs include disclaimers
- **Human in the loop** — caregivers review all reports
- **Explainable results** — category-level indicators with observations
- **Elderly-accessible UI** — large text, high contrast, voice input
- **European context** — loneliness, retirement, bereavement, independence

## Target screening domains

- Social isolation and loneliness
- Mood and motivation changes
- Sleep and appetite
- Grief and bereavement
- Loss of independence
- Health-related distress
- Reduced engagement in enjoyed activities
