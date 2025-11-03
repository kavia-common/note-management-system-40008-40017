from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError

from .db import engine, Base
from .routers_notes import router as notes_router

# Create tables automatically on startup
try:
    Base.metadata.create_all(bind=engine)
except SQLAlchemyError:
    # Let FastAPI show startup error if any
    raise

openapi_tags = [
    {"name": "Health", "description": "Health and system status endpoints."},
    {"name": "Notes", "description": "CRUD operations for managing notes."},
]

app = FastAPI(
    title="Notes API",
    description="A simple Notes management API built with FastAPI and SQLite.",
    version="1.0.0",
    openapi_tags=openapi_tags,
)

# CORS configuration for future frontend use
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", tags=["Health"], summary="Health Check", description="Basic health check endpoint.")
def health_check():
    """Return a simple health status payload."""
    return {"message": "Healthy"}

# Include notes router
app.include_router(notes_router)
