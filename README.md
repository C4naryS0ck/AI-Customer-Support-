# AI Customer Support

Automated customer support agent that monitors a Gmail inbox, classifies incoming emails, drafts and sends replies grounded in a knowledge base, and escalates complex tickets to humans.

## How It Works

1. **Poll Gmail (`app/poller.py`):** Periodically checks the inbox for messages without the `ai-processed` label.
2. **Guardrails (`app/guards.py`):** Skips self-sent emails, automated/no-reply senders, and already-escalated (`needs-human`) threads.
3. **AI Decision (`app/ai/`):** Classifies the email and generates a reply using the knowledge base (`knowledge_base/`) and conversation thread history.
4. **Reply & Label (`app/gmail.py`, `app/pipeline.py`):** Sends the reply in the Gmail thread, marks the message as `ai-processed`, and adds `needs-human` when escalation is required.
5. **Persistence (`app/db.py`, `supabase/migrations/`):** Stores tickets, messages, and processing events in PostgreSQL (Supabase).
6. **Web Server (`app/main.py`):** FastAPI service exposing `GET /health` and running the Gmail poller in a background thread via `lifespan`.

## Project Structure

```text
app/
  ai/            # Classifier, agent, schemas, and decision logic
  config.py      # Pydantic settings loaded from .env
  db.py          # PostgreSQL queries (psycopg)
  gmail.py       # Gmail API client (OAuth2 refresh token)
  guards.py      # Skip/safety rules for incoming emails
  main.py        # FastAPI app + background poller lifespan
  pipeline.py    # End-to-end message handling pipeline
  poller.py      # Polling loop
evals/           # Evaluation datasets and runners
knowledge_base/  # Markdown support docs
scripts/         # OAuth refresh token, Gmail check, and KB seeding scripts
supabase/        # SQL migrations
render.yaml      # Render deployment blueprint
```

## Local Setup

### Prerequisites

- Python 3.13+
- [`uv`](https://docs.astral.sh/uv/)
- PostgreSQL / Supabase database
- Google Cloud OAuth credentials (`credentials.json`) for Gmail API

### 1. Install dependencies

```bash
uv sync
```

### 2. Configure environment variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

If you need a `GOOGLE_REFRESH_TOKEN`, place `credentials.json` in the project root and run:

```bash
uv run python -m scripts.get_refresh_token
```

### 3. Set up the database & knowledge base

Apply the SQL migration in `supabase/migrations/` to your Postgres database, then seed the knowledge base:

```bash
uv run python -m scripts.seed_knowledge_base
```

### 4. Run locally

Run the FastAPI server (which also starts the background Gmail poller):

```bash
uv run uvicorn app.main:app --reload
```

Or run only the standalone poller:

```bash
uv run python -m app.poller
```

## Deployment (Render)

This repo includes a [`render.yaml`](render.yaml) Blueprint configured for `uv` and Python 3.13:

1. Push your code to GitHub (`.env` and `credentials.json` are excluded by `.gitignore`).
2. In the Render Dashboard, choose **New -> Blueprint** and connect this repository.
3. Fill in the secret environment variables (`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REFRESH_TOKEN`, `DATABASE_URL`, `ANTHROPIC_API_KEY`, `DASHBOARD_PASSWORD`).
4. Deploy and verify `GET /health` returns `{"status": "ok"}`.

> **Note:** On Render's free plan, web services spin down after 15 minutes of inactivity, which also pauses the background poller until the service receives traffic again.
