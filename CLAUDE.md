# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

**Package manager:** `uv` (required — do not use pip directly)

```bash
# Install dependencies
uv sync

# Run development server (auto-reload based on APP_ENV)
uv run python main.py

# Run all tests
uv run pytest

# Run a single test
uv run pytest tests/path/to/test_file.py::test_name

# Lint and format
uv run ruff check .
uv run ruff format .

# Database migrations
uv run alembic upgrade head                               # apply migrations
uv run alembic revision --autogenerate -m "description"  # generate new migration
uv run alembic downgrade -1                               # rollback one step
```

**Docker:**
```bash
docker compose up --build   # build and start (port 4141)
docker compose down         # stop
```

## Environment Setup

Copy `.env.example` to `.env` and set:
- `OPENAI_API_KEY` — required for agent to function
- `APP_API_KEY` — required; all `/chat` requests must include `X-API-Key: <value>` header
- `AUTH_DISABLED=true` — opt-in to disable auth (development only; omitting both causes a 500)
- `DATABASE_URL` — defaults to SQLite; PostgreSQL also supported
- `AGENT_MODEL` — any pydantic-ai model string, defaults to `openai:gpt-4o-mini`
- `CORS_ORIGINS` — comma-separated allowed origins, defaults to `*`
- `APP_ENV` — `development` enables uvicorn auto-reload

**Important:** Run `uv run alembic upgrade head` before starting the server. The app no longer runs `create_all` on startup.

## Architecture

**Request flow:** `POST /chat` → auth check → Pydantic AI agent run → SQLite/Postgres persistence → response

### Key components

| File | Role |
|------|------|
| `app/main.py` | FastAPI app, lifespan (DB init + HTTP client), CORS |
| `app/agent/core.py` | Pydantic AI `Agent` definition using OpenAI GPT-4o-mini |
| `app/agent/context.py` | `AgentDeps` dataclass — dependency injection into agent tools |
| `app/agent/prompts.py` | System prompt template |
| `app/routers/chat.py` | `POST /chat` handler — runs agent, persists `Conversation` record |
| `app/database.py` | Async SQLAlchemy engine + session factory (SQLite default) |
| `app/models.py` | `Conversation` ORM model (id, message, response, created_at) |
| `app/schemas.py` | Pydantic `ChatRequest` / `ChatResponse` models |
| `app/auth.py` | `verify_api_key` FastAPI dependency |

### Agent extensibility

To add tools to the agent, define them in `app/agent/core.py` using the `@agent.tool` decorator. The `AgentDeps` context (`app/agent/context.py`) provides an injected `httpx.AsyncClient` for tools that need to make HTTP calls.

### Database

Schema changes require Alembic migrations. Add/modify models in `app/models.py`, then run `alembic revision --autogenerate`. Migrations live in `alembic/versions/`.

## API

- `GET /health` — returns `{status, version}`
- `POST /chat` — body: `{message: str, conversation_id?: str}`, returns `{response: str, conversation_id: str}`
- `GET /docs` — Swagger UI
