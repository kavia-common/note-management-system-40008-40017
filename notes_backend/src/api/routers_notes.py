"""
Notes router providing CRUD endpoints for managing notes.

Routes:
- POST /notes
- GET /notes
- GET /notes/{id}
- PUT /notes/{id}
- DELETE /notes/{id}
- POST /notes/seed (utility to seed demo data if DB is empty)

Includes pagination on GET /notes via page and page_size query parameters.
"""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from .db import get_db
from .models import Note
from .schemas import NoteCreate, NoteOut, NoteUpdate, PaginatedNotes

router = APIRouter(prefix="/notes", tags=["Notes"])


def _to_note_out(note: Note) -> NoteOut:
    """Map ORM Note -> NoteOut schema."""
    return NoteOut(
        id=note.id,
        title=note.title,
        content=note.content,
        tags=note.get_tags_list() or None,
        created_at=note.created_at,
        updated_at=note.updated_at,
    )


@router.post(
    "",
    response_model=NoteOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create note",
    description="Create a new note with a required title and optional content and tags.",
)
# PUBLIC_INTERFACE
def create_note(payload: NoteCreate, db: Session = Depends(get_db)) -> NoteOut:
    """Create a new note and return it."""
    note = Note(title=payload.title, content=payload.content)
    note.set_tags_list(payload.tags)
    now = datetime.utcnow()
    note.created_at = now
    note.updated_at = now
    db.add(note)
    db.commit()
    db.refresh(note)
    return _to_note_out(note)


@router.get(
    "",
    response_model=PaginatedNotes,
    summary="List notes",
    description="List notes with pagination using page (1-based) and page_size query parameters.",
)
# PUBLIC_INTERFACE
def list_notes(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
) -> PaginatedNotes:
    """Return paginated list of notes."""
    total: int = db.query(func.count(Note.id)).scalar() or 0
    offset = (page - 1) * page_size
    rows = (
        db.query(Note)
        .order_by(Note.created_at.desc(), Note.id.desc())
        .offset(offset)
        .limit(page_size)
        .all()
    )
    items = [_to_note_out(n) for n in rows]
    return PaginatedNotes(items=items, total=total, page=page, page_size=page_size)


@router.get(
    "/{note_id}",
    response_model=NoteOut,
    summary="Get note by id",
    description="Retrieve a single note by its unique identifier.",
)
# PUBLIC_INTERFACE
def get_note(note_id: int, db: Session = Depends(get_db)) -> NoteOut:
    """Retrieve a note by id or raise 404."""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return _to_note_out(note)


@router.put(
    "/{note_id}",
    response_model=NoteOut,
    summary="Update note",
    description="Update fields of an existing note by id.",
)
# PUBLIC_INTERFACE
def update_note(note_id: int, payload: NoteUpdate, db: Session = Depends(get_db)) -> NoteOut:
    """Update and return the note; raise 404 if not found."""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")

    if payload.title is not None:
        note.title = payload.title
    if payload.content is not None:
        note.content = payload.content
    if payload.tags is not None:
        note.set_tags_list(payload.tags)

    note.updated_at = datetime.utcnow()
    db.add(note)
    db.commit()
    db.refresh(note)
    return _to_note_out(note)


@router.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete note",
    description="Delete a note by its id. Returns 204 No Content on success.",
)
# PUBLIC_INTERFACE
def delete_note(note_id: int, db: Session = Depends(get_db)) -> None:
    """Delete a note by id; raise 404 if not found."""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    db.delete(note)
    db.commit()
    return None


@router.post(
    "/seed",
    response_model=PaginatedNotes,
    summary="Seed demo data",
    description="Insert a few demo notes if the database is empty. Returns the current list (first page).",
)
# PUBLIC_INTERFACE
def seed_notes(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1, description="Page number to return after seeding"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page to return after seeding"),
) -> PaginatedNotes:
    """Seed database with demo notes if empty, then return paginated list."""
    count: int = db.query(func.count(Note.id)).scalar() or 0
    if count == 0:
        demo = [
            ("Welcome", "This is your first note.", ["welcome", "intro"]),
            ("FastAPI", "Building a REST API is fast and fun!", ["python", "fastapi"]),
            ("Persistence", "Notes are stored in SQLite using SQLAlchemy.", ["db", "sqlite"]),
        ]
        from datetime import datetime as dt

        now = dt.utcnow()
        for title, content, tags in demo:
            n = Note(title=title, content=content, created_at=now, updated_at=now)
            n.set_tags_list(tags)
            db.add(n)
        db.commit()

    return list_notes(page=page, page_size=page_size, db=db)
