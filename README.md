# InvestWise AI

A full-stack, personalized investment recommendation and financial planning application.

InvestWise AI turns a person's income, expenses, savings, debts, and goals into a transparent, deterministic
financial plan — a monthly surplus, an emergency fund target, a debt-to-income ratio, a retirement corpus and
required SIP, goal-based SIPs, a recommended asset allocation, and a 0–100 financial health score. An optional
AI layer explains that plan in plain English; it never invents or recalculates the numbers.

> **Educational tool only.** InvestWise AI is not personalized financial advice from a licensed advisor. Expected
> returns, inflation, and withdrawal-rate assumptions are configurable estimates, not guarantees. No investment
> is risk-free.

---

## Architecture

```
investwise-ai/
├── backend/                      FastAPI + SQLAlchemy + PostgreSQL
│   ├── app/
│   │   ├── api/                  Route handlers (auth, profile, goals, financial_plan,
│   │   │                          simulator, ai, stocks, mutual_funds, market_analyzer,
│   │   │                          market_intelligence, metrics)
│   │   ├── core/                 Config + JWT/password security
│   │   ├── database/             SQLAlchemy engine/session/base
│   │   ├── models/               3 core ORM tables (users, financial_goals, financial_plans)
│   │   ├── schemas/              Pydantic request/response models
│   │   ├── jobs/                 Startup & scheduled market analysis runner
│   │   ├── services/
│   │   │   ├── financial_engine.py        Core formulas: surplus, savings rate, emergency
│   │   │   │                              fund, DTI ratio, inflation, retirement corpus, SIP
│   │   │   ├── retirement_calculator.py   Retirement readiness score
│   │   │   ├── goal_calculator.py         Per-goal inflation-adjusted SIP
│   │   │   ├── asset_allocation.py        Equity/debt/gold/cash allocation engine
│   │   │   ├── health_score.py            0–100 financial health score
│   │   │   ├── recommendation_engine.py   Orchestrates everything + priority engine
│   │   │   ├── ai_explainer.py            LLM explanation layer (numbers are read-only input)
│   │   │   ├── plan_builder.py            Assembles User profile + goals into engine inputs
│   │   │   ├── metrics_service.py         Model evaluation & JSON metrics tracking
│   │   │   ├── stock_analyzer/            Live Yahoo/Zerodha equity scoring & ranking
│   │   │   ├── mutual_fund_analyzer/      Live MFAPI/Kuvera NAV consistency & ranking
│   │   │   └── market_intelligence/       Live RSS news, sentiment, RBI & World Bank macro data
│   │   ├── seed.py               Demo user + demo plan seeder
│   │   └── main.py               FastAPI app entrypoint
│   ├── alembic/                  DB migrations
│   ├── tests/                    Unit & API tests (pytest) — 88 tests
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/                     React + Vite + TypeScript + Tailwind
│   └── src/
│       ├── pages/                Landing, Login, Signup, ProfileSetup, Dashboard, Goals,
│       │                         InvestmentPlan, Simulator, AIAdvisor, StockAnalyzer,
│       │                         MutualFundAnalyzer, MarketIntelligence, MarketNews,
│       │                         ModelPerformance, Settings
│       ├── components/           Sidebar, AppLayout, StatCard, ProgressBar, PriorityBadge, …
│       ├── services/api.ts       Axios client + typed API wrappers
│       ├── hooks/useAuth.tsx     JWT auth context
│       └── types/index.ts        Shared TypeScript types
│
└── docker-compose.yml            Backend + frontend (with optional local-db PostgreSQL profile)
```

**Separation of concerns is intentional and load-bearing:** every number shown in the UI is produced by
`backend/app/services/*.py`. The `/api/ai/explain-plan` endpoint sends the *already-computed* plan to the LLM
and instructs it only to explain the numbers — never to recompute or alter them. If no `OPENAI_API_KEY` is
configured, a rule-based fallback explanation is generated instead, so the feature degrades gracefully.

---

## Tech Stack

- **Frontend:** React 18, Vite, TypeScript, Tailwind CSS, React Router, Axios, Recharts
- **Backend:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, JWT auth (python-jose + passlib)
- **Database:** PostgreSQL 16
- **AI (optional):** any OpenAI-compatible chat completions endpoint

---

## Quick Start (Docker — recommended)

1. Create `backend/.env` from `backend/.env.example` and point `DATABASE_URL` to your PostgreSQL / Supabase instance:
   ```bash
   cp backend/.env.example backend/.env
   ```
2. Build and start the backend + frontend (connects to the `DATABASE_URL` in `backend/.env`, runs migrations, and seeds demo data):
   ```bash
   docker compose up --build
   ```
   *(Or include `--profile local-db` if you want to run the bundled local `postgres:16-alpine` container instead of Supabase: `docker compose --profile local-db up --build`.)*

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- Interactive API docs (Swagger): http://localhost:8000/docs

**Demo login:** `demo@investwise.ai` / `Demo@1234`

---

## Manual Setup (without Docker)

### 1. Start PostgreSQL

```bash
docker run --name investwise-db \
  -e POSTGRES_USER=investwise \
  -e POSTGRES_PASSWORD=investwise \
  -e POSTGRES_DB=investwise \
  -p 5432:5432 \
  -d postgres:16-alpine
```

(Or point `DATABASE_URL` in `backend/.env` at any PostgreSQL instance you already have.)

### 2. Backend setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # edit if your DB credentials differ

# Run database migrations
alembic upgrade head

# Seed a demo user with a generated financial plan
python -m app.seed

# Start the API server
uvicorn app.main:app --reload --port 8000
```

The API is now live at http://localhost:8000 (docs at `/docs`).

### 3. Frontend setup

```bash
cd frontend
npm install
cp .env.example .env             # VITE_API_BASE_URL should point at the backend
npm run dev
```

The app is now live at http://localhost:5173.

---

## Running Tests

```bash
cd backend
pip install -r requirements.txt   # includes pytest
pytest -q
```

31 unit tests cover the financial engine, asset allocation, health score, and the end-to-end recommendation
engine (negative surplus, high-interest debt, funding gaps, inflation adjustments, disclaimers, etc.).

---

## Configuring the AI Explanation Feature

`POST /api/ai/explain-plan` works out of the box with a rule-based explanation. To enable a real LLM
explanation, set in `backend/.env`:

```
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

Any OpenAI-compatible endpoint works (OpenAI, Azure OpenAI-compatible gateways, local proxies, etc.) — just
change `OPENAI_BASE_URL` and `OPENAI_MODEL` accordingly. If the key is missing or the call fails for any
reason, the API transparently falls back to the rule-based explanation rather than erroring out.

---

## Key API Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/api/auth/register` | Create an account |
| POST | `/api/auth/login` | Log in, receive a JWT |
| GET | `/api/auth/me` | Current user |
| POST / GET / PUT | `/api/profile` | Create, fetch, update financial profile |
| POST / GET / PUT / DELETE | `/api/goals` | Manage financial goals |
| POST | `/api/financial-plan/generate` | Run the recommendation engine, persist a plan snapshot |
| GET | `/api/financial-plan/latest` | Fetch the most recently generated plan |
| POST | `/api/simulator/calculate` | What-if scenario comparison |
| POST | `/api/ai/explain-plan` | Get a plain-language explanation of the latest (or a specific) plan |

Full interactive documentation (request/response schemas) is available at `/docs` once the backend is running.

---

## Financial Assumptions (all configurable)

| Assumption | Default | Where |
|---|---|---|
| Inflation rate | 6% | Settings page / `PlanAssumptions` |
| Safe withdrawal rate (retirement corpus) | 4% | Settings page / `PlanAssumptions` |
| Expected annual return — Conservative | 8% | `financial_engine.EXPECTED_RETURN_BY_RISK` |
| Expected annual return — Moderate | 10% | `financial_engine.EXPECTED_RETURN_BY_RISK` |
| Expected annual return — Aggressive | 12% | `financial_engine.EXPECTED_RETURN_BY_RISK` |
| Emergency fund — stable income | 6 months of essential expenses | `financial_engine.EMERGENCY_FUND_MONTHS` |
| Emergency fund — moderately stable income | 9 months | same |
| Emergency fund — unstable income | 12 months | same |

---

## Demo User

Seeded automatically by `python -m app.seed` (or the Docker Compose `backend` service on first boot):

| Field | Value |
|---|---|
| Email | demo@investwise.ai |
| Password | Demo@1234 |
| Age | 25 |
| Monthly Income | ₹80,000 |
| Monthly Expenses | ₹35,000 |
| Emergency Fund | ₹100,000 |
| Dependents | 2 |
| Retirement Age | 60 |
| Monthly EMI | ₹10,000 (home loan) |
| Risk Tolerance | Moderate |

This user already has a generated financial plan and three sample goals (retirement, buying a house, and
child's education) so you can explore the Dashboard, Investment Plan, and AI Advisor pages immediately.

---

## Disclaimer

This application is provided for educational and financial-planning purposes only. It does not constitute
personalized advice from a licensed financial advisor, does not guarantee any investment returns, does not
recommend individual stocks or securities, and does not claim any investment is risk-free. Please consult a
certified financial advisor before making significant financial decisions.
