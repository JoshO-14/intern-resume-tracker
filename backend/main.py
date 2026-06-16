"""
main.py — Application entry point.

FastAPI reads this file when you run `uvicorn main:app`.
It creates the app, attaches middleware, and registers all routers.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.database import Base, engine
from app.routers import health
from app.routers import auth
from app.routers import folders
from app.routers import entries

# Load environment variables from .env before anything else runs
load_dotenv()

# Create all database tables that don't already exist.
# In development this is convenient; in production, Alembic migrations handle this instead.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Internship Resume Tracker API")

# CORS (Cross-Origin Resource Sharing) allows the frontend (localhost:5173)
# to make API calls to the backend (localhost:8000).
# Without this, the browser would block the requests for security reasons.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,  # Required for cookies to be sent cross-origin
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers — each router groups related endpoints under a common prefix
app.include_router(health.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(folders.router, prefix="/api")
app.include_router(entries.router, prefix="/api")
