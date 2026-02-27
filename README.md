# FinalMeeting AI

**Enterprise-Grade Meeting Intelligence Platform**

Transform raw meeting transcripts into structured intelligence — executive summaries, timeline segmentation, highlights, lowlights, and key entities — in seconds.

![License](https://img.shields.io/badge/license-MIT-blue)
![Python](https://img.shields.io/badge/python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![Next.js](https://img.shields.io/badge/Next.js-15-black)
![Docker](https://img.shields.io/badge/docker-compose-2496ED)

---

## Overview

FinalMeeting AI accepts timestamped meeting transcripts and returns a fully structured intelligence report via a single API call. Built with a FastAPI backend, a Next.js frontend, and OpenRouter for LLM inference.

```
Transcript In  →  Parse  →  LLM  →  Structured JSON Out  →  UI Render
```

**Input format:**
```
00:00:05 | Speaker Name | Spoken content here
```

**Output:**
```json
{
  "executive_summary": "...",
  "timeline_sections": [...],
  "highlights": [...],
  "lowlights": [...],
  "keywords": [...]
}
```

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   Docker Network                    │
│                                                     │
│   ┌─────────────────┐       ┌─────────────────┐    │
│   │    Frontend      │ ───▶ │    Backend       │    │
│   │  Next.js :3000   │      │  FastAPI :8000   │    │
│   │  App Router      │      │  + Uvicorn       │    │
│   │  Tailwind CSS    │      │  + OpenRouter    │    │
│   │  shadcn/ui       │      │  LLM Inference   │    │
│   └─────────────────┘       └─────────────────┘    │
│           │                         │               │
└───────────┼─────────────────────────┼───────────────┘
            ▼                         ▼
      localhost:3000           localhost:8000
```

Frontend proxies all API calls through a Next.js route handler (`/api/analyze`) — the OpenRouter API key never touches the browser.

---

## Project Structure

```
finalround-ai/
├── alt-backend/
│   ├── main.py                    # FastAPI app entrypoint
│   ├── pyproject.toml             # Python dependencies (uv)
│   ├── Dockerfile                 # Backend container
│   ├── docker-compose.yml         # Orchestrates both services
│   ├── .env.example               # Environment variable template
│   └── app/
│       ├── config.py              # Settings (API key, model slug)
│       ├── models.py              # Pydantic request/response schemas
│       ├── parser.py              # Transcript line parser (regex)
│       ├── llm.py                 # Async OpenRouter inference client
│       └── routes/
│           └── analyze.py         # POST /api/analyze
│
└── alt-backend/frontend/
    ├── app/
    │   ├── globals.css            # Dark theme + animations
    │   ├── layout.tsx             # Root layout
    │   ├── page.tsx               # Section composition
    │   └── api/
    │       └── analyze/
    │           └── route.ts       # Proxy → backend
    ├── components/
    │   ├── sections/
    │   │   ├── Navbar.tsx
    │   │   ├── Hero.tsx
    │   │   ├── TrustMarquee.tsx
    │   │   ├── Problem.tsx
    │   │   ├── Solution.tsx
    │   │   ├── UseCases.tsx
    │   │   ├── Differentiators.tsx
    │   │   ├── Analyzer.tsx       # ⭐ Core interactive section
    │   │   └── Footer.tsx
    │   └── results/
    │       ├── ExecutiveSummary.tsx
    │       ├── Timeline.tsx
    │       └── Insights.tsx
    ├── lib/
    │   └── types.ts               # TypeScript types (matches backend schema)
    ├── next.config.ts             # standalone output for Docker
    └── Dockerfile                 # Multi-stage frontend container
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 15, React 19, TypeScript |
| Styling | Tailwind CSS, shadcn/ui |
| Backend | FastAPI, Python 3.12 |
| Package Manager | uv |
| LLM Inference | OpenRouter (configurable model) |
| HTTP Client | httpx (async) |
| Validation | Pydantic v2 |
| Containerisation | Docker + Docker Compose |

---

## Getting Started

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) + [Docker Compose](https://docs.docker.com/compose/)
- An [OpenRouter](https://openrouter.ai/) API key

---

### Option A — Docker (Recommended)

**1. Clone the repo**
```bash
git clone https://github.com/your-username/finalround-ai.git
cd finalround-ai/alt-backend
```

**2. Set your environment variables**
```bash
cp .env.example .env
```

Edit `.env`:
```env
OPENROUTER_API_KEY=sk-or-v1-your-key-here
OPENROUTER_MODEL=openai/gpt-4o-mini
```

**3. Build and run**
```bash
docker compose up --build
```

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |

**4. Tear down**
```bash
docker compose down
```

---

### Option B — Local Development

**Backend**
```bash
cd alt-backend

# Install uv if you don't have it
pip install uv

# Install dependencies
uv sync

# Copy and fill in env vars
cp .env.example .env

# Start backend
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend**
```bash
cd alt-backend/frontend

# Install dependencies
npm install

# Start frontend
npm run dev
```

---

## API Reference

### `POST /api/analyze`

Accepts a raw transcript and returns structured meeting intelligence.

**Request**
```json
{
  "transcript": "00:00:05 | Elon Musk | Thanks everyone for joining..."
}
```

**Response `200`**
```json
{
  "executive_summary": "A high-level summary of the meeting...",
  "timeline_sections": [
    {
      "timestamp_range": "00:00:05 – 00:02:28",
      "title": "Opening: AI momentum and accessibility",
      "summary": "Speakers discussed the pace of AI development...",
      "speakers_involved": ["Elon Musk", "Sam Altman"]
    }
  ],
  "highlights": [
    "AI productivity gains are enabling 5-person startups to do the work of 50"
  ],
  "lowlights": [
    "Generative AI can produce convincing misinformation at scale"
  ],
  "keywords": [
    "AGI", "alignment", "UBI", "watermarking", "LLM"
  ]
}
```

**Response `422`** — Malformed request body (Pydantic validation error)

**Health check**
```
GET /health → { "status": "ok" }
```

Full interactive docs available at **`/docs`** when the backend is running.

---

## Transcript Format

Each line must follow:
```
HH:MM:SS | Speaker Name | Spoken content
```

Example:
```
00:00:05 | Alice | Thanks everyone for joining today.
00:00:18 | Bob   | Happy to be here. Let's get started.
00:00:35 | Alice | First agenda item — Q3 results.
```

- Malformed lines are silently skipped
- Blank lines and headers are ignored
- Timestamps must be `HH:MM:SS` or `MM:SS`

---

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `OPENROUTER_API_KEY` | ✅ | Your OpenRouter API key |
| `OPENROUTER_MODEL` | ✅ | Model slug e.g. `openai/gpt-4o-mini` |

> The API key is only ever read server-side. It is never exposed to the browser or included in the frontend bundle.

---

## Design Highlights

- **Deterministic JSON output** — LLM is prompted with `response_format: json_object` and temperature `0.2` for consistent, schema-valid responses
- **Async end to end** — `httpx.AsyncClient` keeps FastAPI non-blocking under concurrent load  
- **Proxy architecture** — Next.js route handler forwards requests to the backend inside Docker, keeping secrets server-side
- **Multi-stage Docker builds** — Frontend image uses Next.js `standalone` output, keeping the production image lean
- **Health check gating** — `depends_on` with `condition: service_healthy` ensures the backend is fully ready before the frontend container starts

---

## License

MIT © 2026 FinalMeeting AI
