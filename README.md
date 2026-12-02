# RevizPro

Dark-themed, responsive site for learning System Design, DSA, Operating Systems, Computer Networks,
OOP and DBMS, with animated step-by-step visualizations, code, worked examples, quizzes and cheat sheets.

- **Frontend:** React + Vite (in `client/`)
- **Backend:** Python FastAPI (in `server/main.py`), serves JSON content and the built frontend

## 1. Prerequisites

| Tool | Version | Why |
|---|---|---|
| Python | 3.10+ | Runs the FastAPI backend and the content tools |
| Node.js + npm | 18+ (https://nodejs.org) | Only to install and build the React client. Python cannot compile JSX. Not needed once `client/dist` is built. |

Check: `python --version` and `node --version` (use `python3` on Linux/macOS/WSL).

## 2. Install (once)

From the project folder (a virtual environment is recommended for Python):

    python -m venv .venv
    .venv\Scripts\activate            # Windows (PowerShell/CMD)
    # source .venv/bin/activate       # Linux / macOS / WSL

    npm run install:all               # root deps + client deps + pip install -r server/requirements.txt

Or manually:

    pip install -r server/requirements.txt
    npm install
    npm install --prefix client

## 3. Run

### Development (hot reload)

    npm run dev

- Web app: http://localhost:5173 (Vite proxies `/api` to the backend)
- API: http://localhost:4000  (interactive docs at http://localhost:4000/docs)

Run them separately in two terminals with `npm run api` and `npm run web`.

### Production (single server)

    npm start

Builds the client into `client/dist`, then FastAPI serves both the API and the site on http://localhost:4000.
If you have already built, you can skip Node entirely:

    python -m uvicorn main:app --port 4000 --app-dir server

## 4. Project layout

- `server/main.py`                      FastAPI app (all `/api` routes, static serving of `client/dist`)
- `server/requirements.txt`             Python dependencies
- `server/data/`                        System Design content (topics.json, concepts.json, cases.json, quiz*.json, ...)
- `server/data/subjects/<id>/`          DSA / OS / CN / OOP / DBMS content: `meta.json`, `topics/*.json`, `quiz*.json`, `cheatsheet*.json`
- `client/src/`                         React app; `engine/` is the visualizer (array, grid, diagram, sequence, timeline, table, code)
- `docs/CONTENT_SCHEMA.md`              How to add or edit content
- `tools/validate_content.py`           Content validator
- `tools/gen/`                          Generators that produce topic JSON by running the real algorithms
- `server/index.js`, `server/subjects.js`  Legacy Express backend, no longer used (safe to delete)

## 5. Working with content

    python tools/validate_content.py all      # must print OK
    python tools/gen/dsa3_adv1.py             # regenerate one content file (each generator writes its JSON)

Restart the API after changing content (`--reload` does this for Python files only; JSON is read at startup,
so restart `npm run api` or touch `server/main.py`).

## 6. Troubleshooting

- `'python' is not recognized` on Windows: reinstall Python with "Add to PATH", or use `py` instead of `python`.
- `uvicorn` not found: activate the virtual environment and re-run `pip install -r server/requirements.txt`.
- Blank page or API errors in dev: make sure the API is running on port 4000.
- Port in use: change `--port` in the `api` script and the proxy target in `client/vite.config.js`.
