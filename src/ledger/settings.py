"""Application settings supplied through environment variables."""

import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///ledger.db")

CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5500,http://127.0.0.1:5500",
).split(",")
