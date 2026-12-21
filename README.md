# HireLens — Resume Analyzer & Job Matcher

HireLens is a full-stack, transparent, and explainable resume analysis platform designed for job seekers, graduates, and professionals. HireLens uses a deterministic matching engine (no LLM calls) that produces clear, mathematically grounded scores:

- **40% Skill Match**: Required vs. preferred technical skills evaluated against an extensive domain taxonomy.
- **30% Normalized Term-Frequency Cosine Similarity**: Evaluates textual and vocabulary similarity while remaining robust across document length variations.
- **15% Experience & Education Alignment**: Rule-based degree level and years-of-experience verification against job requirements.
- **15% ATS Health**: Structural section completeness, action verb density, and quantifiable metric checks.

---

## Key Features

1. **Deterministic Matching Engine**:
   - Transparent, explainable scoring breakdown (Overall, Skill, Text Similarity, Experience/Education, ATS).
   - Dynamic skill taxonomy covering 180+ tech skills across Frontend, Backend, Data, and AI/ML roles.
   - Comprehensive role recommendation ranking based strictly on extracted candidate skills.

2. **Persistent Analyses & User Isolation**:
   - Secure JWT-based authentication with bcrypt password hashing (enforcing 72-byte truncation safety).
   - Strict server-side ownership enforcement on all uploaded resumes, job descriptions, and analyses.

3. **PDF Report Generation**:
   - Branded PDF report export generated on-demand via `reportlab`.
   - Uses stored analysis data directly without rerunning compute-intensive matching.
   - Authenticated and strictly user-isolated (`GET /api/v1/analysis/{analysis_id}/report`).
   - Includes score breakdown, matched vs. missing skills, prioritized gaps, and recommendations.

4. **Production Configuration & Security**:
   - Environment-driven configuration (`ENVIRONMENT=development` vs `ENVIRONMENT=production`).
   - Production validation: enforces a strong `JWT_SECRET_KEY`, Postgres `DATABASE_URL`, explicit `https://` CORS origins, and rejects wildcard CORS.
   - Rate limits on auth, uploads, and analysis endpoints; streaming 5 MB upload cap; per-user isolation on every resource.
   - Security headers on API responses; Swagger/ReDoc disabled in production.

---

## Technology Stack

- **Backend**:
  - Python 3.11+
  - FastAPI
  - Pydantic v2
  - SQLAlchemy 2.0 & Alembic
  - PyMuPDF & python-docx
  - scikit-learn & NumPy
  - ReportLab 4.x/5.x
  - SQLite (Local Dev) / PostgreSQL (Production)

- **Frontend**:
  - React 18
  - Vite
  - Tailwind CSS
  - React Router v6
  - Lucide React Icons

---

## Project Structure

```
HireLens/
├── backend/
│   ├── alembic/                 # Database schema migrations
│   ├── app/
│   │   ├── core/                # Configuration, JWT security, exceptions
│   │   ├── db/                  # Database session & engine
│   │   ├── models/              # SQLAlchemy models (User, Resume, JobDescription, Analysis)
│   │   ├── repositories/        # Database access layers
│   │   ├── routers/             # FastAPI routers (auth, resumes, analysis, health)
│   │   ├── schemas/             # Pydantic validation schemas
│   │   ├── services/            # Matching engine, parser, taxonomy, PDF generator
│   │   └── main.py              # Application entry point
│   ├── tests/                   # Pytest automated test suite (139 tests)
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── api/                 # fetch-based API clients
│   │   ├── components/          # Reusable UI components
│   │   ├── context/             # AuthContext state
│   │   ├── pages/               # Landing, Auth, Upload, Analyze, Results, History
│   │   └── __tests__/           # Vitest frontend tests (15 tests)
│   ├── package.json
│   ├── vite.config.js
│   └── .env.example
├── PROJECT_PLAN.md
└── README.md
```

---

## Local Development Setup

### 1. Backend Setup

```bash
cd backend

# Create virtual environment (if not already created)
python -m venv .venv
.\.venv\Scripts\activate   # Windows
# or: source .venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env

# Run database migrations
alembic upgrade head

# Start development server on port 8001
python -m uvicorn app.main:app --reload --port 8001
```

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
copy .env.example .env

# Start Vite development server
npm run dev
```

---

## Verification & Testing Commands

### Backend Test Suite
```bash
cd backend
python -m pytest -q
# Output: 139 passed
```

### Frontend Test Suite
```bash
cd frontend
npm test -- --run
# Output: 4 test suites passed, 15 tests passed
```

### Frontend Production Build
```bash
cd frontend
npm run build
# Output: dist/ bundle created cleanly
```

### Live PDF Download Verification
```bash
cd backend
python scripts/verify_live_pdf_download.py
# Output: Verified authenticated download, %PDF- binary header, 401 unauth guard, 404 isolation
```

---

## Going Live (Render Blueprint + Neon Postgres)

The repo ships `render.yaml` for Render and `vercel.json` for Vercel.

1. **Database (Neon, free, no expiry)**: create a Neon project and copy the connection string (`postgresql://user:pass@ep-xxx.region.aws.neon.tech/neondb?sslmode=require`). Render's own free Postgres expires after 30 days, so it is not used.
2. **Render**: New -> Blueprint -> connect this repo. When prompted, paste the Neon URL as `DATABASE_URL`. The blueprint creates `hirelens-api` (FastAPI, runs `alembic upgrade head` on boot, health check `/api/v1/health`) and `hirelens-frontend` (static Vite build).
3. **CORS**: `CORS_ORIGINS` and `ALLOWED_HOSTS` in `render.yaml` must match the real service URLs Render assigns. If the service names are taken, Render appends a suffix — update both values and the `connect-src` CSP entry to match.
4. **Alternative frontend host (Vercel)**: import the repo, root directory `frontend`, env `VITE_API_URL` and `VITE_API_BASE_URL` = the Render API URL. Add the Vercel URL to `CORS_ORIGINS` on the API, and replace `https://hirelens-api.onrender.com` in the CSP `connect-src` if the API URL differs.

Required production env vars on the API:

- `ENVIRONMENT=production`
- `DATABASE_URL=postgresql://...` (sqlite is rejected in production)
- `JWT_SECRET_KEY=<at least 32 random chars; openssl rand -hex 32>`
- `CORS_ORIGINS=https://<frontend-host>` (explicit `https://` origins, comma-separated)
- `ALLOWED_HOSTS=<api-host>` (optional, recommended)
