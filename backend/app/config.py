"""
config.py
Description: Reads settings from environment variables (or a local .env file).
Outputs: DATABASE_URL, SESSION_SECRET constants used by the rest of the backend.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# the .env lives at the repo root so docker compose and the backend share it
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://roommate:roommate@localhost:5432/roommate"
)
SESSION_SECRET = os.environ.get("SESSION_SECRET", "dev-only-secret")

# Render serves over https, so cookies are marked secure there; localhost is plain http
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "false").lower() == "true"
