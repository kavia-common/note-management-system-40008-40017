"""
Pydantic models (schemas) for the Notes API requests and responses.
"""
from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class NoteBase(BaseModel):
    title: str = Field(..., description="Title of the note", min_length=1, max_length=255)
    content: Optional[str] = Field(None, description="Content body of the note")
    tags: Optional[List[str]] = Field(
        default=None, description="Optional list of tags for the note"
    )

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, v: Optional[List[str]]) -> Optional[List[str]]:
        if v is None:
            return v
        # Normalize and ensure strings
        cleaned = []
        for item in v:
            if item is None:
                continue
            s = str(item).strip()
            if s:
                cleaned.append(s)
        return cleaned or None


class NoteCreate(NoteBase):
    pass


class NoteUpdate(BaseModel):
    title: Optional[str] = Field(None, description="Updated title", min_length=1, max_length=255)
    content: Optional[str] = Field(None, description="Updated content")
    tags: Optional[List[str]] = Field(None, description="Updated list of tags")

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, v: Optional[List[str]]) -> Optional[List[str]]:
        if v is None:
            return v
        cleaned = []
        for item in v:
            if item is None:
                continue
            s = str(item).strip()
            if s:
                cleaned.append(s)
        return cleaned or None


class NoteOut(BaseModel):
    id: int = Field(..., description="Unique identifier of the note")
    title: str = Field(..., description="Title of the note")
    content: Optional[str] = Field(None, description="Content of the note")
    tags: Optional[List[str]] = Field(None, description="List of tags on the note")
    created_at: datetime = Field(..., description="Creation timestamp (UTC)")
    updated_at: datetime = Field(..., description="Last update timestamp (UTC)")

    class Config:
        from_attributes = True


class PaginatedNotes(BaseModel):
    items: List[NoteOut] = Field(..., description="List of notes for the current page")
    total: int = Field(..., description="Total number of notes available")
    page: int = Field(..., description="Current page number (1-based)")
    page_size: int = Field(..., description="Number of items per page")
