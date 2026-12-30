# new_test — TIA Frontend-to-Backend Demo App

A tiny demo web app built to evaluate how **TIA (Technical Impact Analysis)** detects frontend changes that affect a FastAPI backend.

- **Data:** In-memory Python dictionaries only (`USERS` and `SESSIONS`). No database, no real passwords, tokens, or secrets.
- **Backend:** `backend/main.py` (Python FastAPI)
- **Frontend:** `frontend/index.html`, `frontend/app.js`, `frontend/style.css` (HTML, CSS, plain JavaScript)

## Features
1. Register (`POST /api/register`)
2. Login (`POST /api/login`)
3. View profile (`GET /api/profile`)
4. Update display name (`PUT /api/profile`)
5. Logout (`POST /api/logout`)

## Run locally
```bash
pip install -r requirements.txt
uvicorn backend.main:app --host 127.0.0.1 --port 8010
```
Open `http://127.0.0.1:8010` in your browser.
