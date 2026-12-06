# CLAUDE.md — Agent Guardrails & Workflow Map

## Project Overview
A zero-cost, installable Progressive Web App (PWA) for grassroots BGMI esports scrims, custom room management, and live tournament standings.
- **Stack:** Vue 3 (Composition API) + Vite + Tailwind CSS | Python Flask + SQLAlchemy + JWT | PostgreSQL (`db.create_all()`).
- **Legal/Branding:** 100% independent branding. No Krafton/BGMI trademarks. Free-to-play points/badges only (no real-money entry fees).

## UI Design & Authentication Rules
- **Theme:** Dark mode by default (`bg-[#0B0F19]`, cards `bg-[#131A2A]`, accent `amber-500`, live status `emerald-500`).
- **Mobile Navigation:** Use a fixed bottom tab bar on mobile (`< 768px`) and a clean top navbar on desktop.
- **Zero-Cost Auth:** Support Email + Password JWT login (`POST /api/auth/login`) AND optional Reverse WhatsApp Verification (`GET /api/auth/whatsapp-code` + `POST /api/auth/whatsapp-webhook`) so users never trigger paid outbound WhatsApp OTP templates.


## Commands
- **Run Backend:** `cd backend && flask --app app run --debug`
- **Run Tests:** `cd backend && pytest -v`
- **Run Frontend:** `cd frontend && npm run dev`
- **Build Frontend PWA:** `cd frontend && npm run build`

## Strict File Ownership & Coding Rules
1. **Database Schema:** ALL SQLAlchemy models live exclusively in `backend/models.py`. Do not create separate model files or Alembic migrations; rely on `db.create_all()`.
2. **Scoring Logic:** ALL placement points, finish points, and tie-breaker sorting live exclusively in `backend/utils/scoring.py`. Never write point math inside route files.
3. **Validation Logic:** BGMI UID format checks (9–12 numeric digits) and roster checks live in `backend/utils/validators.py`.
4. **API Routes:** Group routes strictly by domain blueprint inside `backend/routes/` (`auth.py`, `squads.py`, `tournaments.py`, `slots.py`, `standings.py`).
5. **Frontend HTTP:** All API calls from Vue MUST go through `frontend/src/api/client.js` (configured with `VITE_API_BASE_URL` and JWT Bearer interceptor). Never use raw `fetch()`.
6. **Zero-Cost Media:** Never store binary image files in PostgreSQL or local disk. Store external image URLs (`screenshot_url`) only.

## Definition of Done
Before completing any task:
1. Ensure all new backend logic has corresponding assertions in `backend/tests/test_workflow.py`.
2. Run `cd backend && pytest -v` and confirm 100% pass rate.
3. Verify no hardcoded `localhost` URLs exist outside `config.py` or `.env.example`.
