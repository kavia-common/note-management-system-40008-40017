"""
SQLAlchemy ORM models for the Notes API.
"""
from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import Mapped

from .db import Base


class Note(Base):
    """ORM model representing a note."""

    __tablename__ = "notes"

    id: Mapped[int] = Column(Integer, primary_key=True, index=True)
    title: Mapped[str] = Column(String(255), nullable=False, index=True)
    content: Mapped[Optional[str]] = Column(Text, nullable=True)
    tags: Mapped[Optional[str]] = Column(Text, nullable=True)  # stored as comma-separated
    created_at: Mapped[datetime] = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    updated_at: Mapped[datetime] = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)

    def get_tags_list(self) -> List[str]:
        """Return tags as list from the stored comma-separated string."""
        if not self.tags:
            return []
        return [t for t in (tag.strip() for tag in self.tags.split(",")) if t]

    def set_tags_list(self, tags: Optional[List[str]]) -> None:
        """Set tags list by joining into a CSV string."""
        if not tags:
            self.tags = None
        else:
            # de-duplicate while preserving order
            seen = set()
            filtered = []
            for t in tags:
                t = (t or "").strip()
                if not t or t in seen:
                    continue
                seen.add(t)
                filtered.append(t)
            self.tags = ",".join(filtered)
