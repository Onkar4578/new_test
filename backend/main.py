"""Small in-memory FastAPI demo backend for TIA frontend-impact testing.

Demo data only: no database, no real passwords, tokens, or secrets.
"""
from __future__ import annotations

import hashlib
import secrets
from pathlib import Path
from typing import Dict, Optional

from fastapi import FastAPI, Header, HTTPException, status
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI(title="TIA Demo App", version="1.0.0")

# In-memory demo storage (cleared on restart)
USERS: Dict[str, dict] = {}
SESSIONS: Dict[str, str] = {}

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


class RegisterRequest(BaseModel):
    username: str = Field(min_length=2, max_length=40)
    name: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=4, max_length=80)


class LoginRequest(BaseModel):
    username: str
    password: str


class UpdateProfileRequest(BaseModel):
    name: str = Field(min_length=1, max_length=80)


class UserProfile(BaseModel):
    username: str
    name: str


class LoginResponse(BaseModel):
    session_id: str
    username: str
    name: str


def _demo_hash(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _current_user(x_demo_session: Optional[str]) -> dict:
    if not x_demo_session or x_demo_session not in SESSIONS:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not logged in")
    username = SESSIONS[x_demo_session]
    user = USERS.get(username)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unknown user")
    return user


@app.post("/api/register", response_model=UserProfile, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest):
    key = payload.username.strip().lower()
    if key in USERS:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already registered")
    USERS[key] = {
        "username": key,
        "name": payload.name.strip(),
        "pass_hash": _demo_hash(payload.password),
    }
    return {"username": USERS[key]["username"], "name": USERS[key]["name"]}


@app.post("/api/login", response_model=LoginResponse)
def login(payload: LoginRequest):
    key = payload.username.strip().lower()
    user = USERS.get(key)
    if not user or user["pass_hash"] != _demo_hash(payload.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid demo credentials")
    session_id = secrets.token_hex(16)
    SESSIONS[session_id] = key
    return {"session_id": session_id, "username": user["username"], "name": user["name"]}


@app.get("/api/profile", response_model=UserProfile)
def view_profile(x_demo_session: Optional[str] = Header(default=None)):
    user = _current_user(x_demo_session)
    return {"username": user["username"], "name": user["name"]}


@app.put("/api/profile", response_model=UserProfile)
def update_name(payload: UpdateProfileRequest, x_demo_session: Optional[str] = Header(default=None)):
    user = _current_user(x_demo_session)
    user["name"] = payload.name.strip()
    return {"username": user["username"], "name": user["name"]}


@app.post("/api/logout")
def logout(x_demo_session: Optional[str] = Header(default=None)):
    if not x_demo_session or x_demo_session not in SESSIONS:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not logged in")
    del SESSIONS[x_demo_session]
    return {"status": "logged_out"}


if FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
