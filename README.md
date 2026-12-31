# FRIDAY — Personal AI Assistant

FRIDAY is a local-first personal AI assistant: a React command centre talks
to a FastAPI backend that runs deterministic local commands (time, apps,
files, reminders) and falls back to a **local** Ollama model for chat.
The model has no tool access — every action is performed by fixed,
allow-listed handlers in `backend/command_engine.py`.

> Status: stabilisation release after the Phase 0 audit (`docs/AUDIT.md`).
> Not yet a packaged desktop app — the "production" runtime is still the
> Vite dev server + uvicorn (see *Known limitations*).

## Features

- Conversations via local Ollama (`llama3.2:3b` by default), with bounded,
  clearly-labelled memory context
- Deterministic commands: time/date, approved apps (Calculator, Notepad,
  Paint, Explorer, VS Code), approved websites, Google search, approved
  folders, file search (top-level, 3 home folders), file open **with
  confirmation + expiry + revalidation**, reminders (relative & clock times)
- Reminders with backend due-checks, acknowledge + snooze (10 min)
- Explicit memories (`/memory`) with validation and corruption recovery
- Real system telemetry (`/system`) on Windows, macOS and Linux
- Browser voice input/output (Web Speech API; accuracy depends on the
  browser), optional Vosk wake-word + tray on Windows

## Quick start

Prereqs: Python 3.11+, Node 20+, Ollama running locally with the model:

```bash
ollama pull llama3.2:3b
```

Backend (from repo root — the package imports require this):

```bash
python -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt   # Windows: .venv\Scripts\python -m pip ...
.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Frontend:

```bash
cd frontend && npm ci && npm run dev -- --host 127.0.0.1 --strictPort
```

Open http://localhost:5173. On Windows, `Start_FRIDAY.ps1` / `Stop_FRIDAY.ps1`
do the same with preflight checks and write `friday-processes.json`.

### Configuration (environment variables)

| Variable | Default | Purpose |
|---|---|---|
| `FRIDAY_API_TOKEN` | _(unset = off)_ | If set, every route except `/health` requires header `X-Friday-Token: <value>` |
| `VITE_FRIDAY_TOKEN` | _(unset)_ | Frontend counterpart of the token (build-time; dev only) |
| `VITE_API_BASE_URL` | `http://127.0.0.1:8000` | Backend base URL for the frontend |
| `FRIDAY_OLLAMA_URL` | `http://127.0.0.1:11434` | Local model server |
| `FRIDAY_MODEL` | `llama3.2:3b` | Model name |
| `FRIDAY_MODEL_TIMEOUT` | `120` (5–300) | Model request timeout, seconds |
| `FRIDAY_CORS_ORIGINS` | `localhost:5173,127.0.0.1:5173` | Comma-separated CORS allow-list |

For anything beyond single-user local dev, set `FRIDAY_API_TOKEN` (and the
matching frontend value). The backend always binds loopback in the launcher.

### Optional: wake-word + tray (Windows only)

```powershell
.venv\Scripts\python -m pip install -r backend/requirements-voice.txt
# extract the Vosk small English (IN) model into models\vosk-model-small-en-in-0.4
python friday_tray.py
```

## Tests & CI

```bash
python -m pip install -r backend/requirements-dev.txt
python -m pytest backend/tests -q     # 24 tests at this release
cd frontend && npm run lint && npm run build
```

GitHub Actions (`.github/workflows/ci.yml`) runs the backend suite and the
frontend lint/build/audit on Windows, macOS and Linux.

## Architecture

See `docs/ARCHITECTURE.md` (current structure, target design, ADRs) and
`docs/AUDIT.md` (evidence-based baseline audit with reproduced defects).

```
React UI ──api.js──▶ FastAPI ──▶ command_engine (deterministic)
                                └▶ OllamaProvider ──▶ local Ollama
             stores: memory.json / reminders.json (atomic, corruption-safe)
```

## Privacy

Local inference and storage by default. Memories, reminders, conversations
(localStorage), logs and the Vosk model directory are git-ignored. Note:
browser Web Speech recognition may send audio to the browser vendor's
service; the model/context is never sent to a hosted API unless you point
`FRIDAY_OLLAMA_URL` at one.

## Known limitations

- No packaged desktop app yet: Electron is not implemented (the dependency
  exists in `package.json` but is unused); use the dev-server flow above.
- Reminders fire only while a FRIDAY tab is open and polling (backend
  scheduler + native notifications are roadmap Phase 7).
- Conversation history lives in browser `localStorage` (unbounded duplicate
  copies); SQLite memory migration is roadmap Phase 4.
- Wake-word/tray are Windows-only; macOS/Linux use the web UI directly.
- Chat fallback needs a running Ollama with the configured model, otherwise
  `/chat` returns 502 for non-command messages (commands still work).

## Developer

An independent project exploring artificial intelligence, full-stack
development, human-computer interaction and personal productivity automation.
