#  Copyright (c) 2024. Compliance Guard
#  MIT License (see LICENSE)

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

class Project(Base):
    """
    Database model representing a Compliance Project (e.g. 'SaaS Audit 2026').
    Assets are grouped under a project to allow multi-tenant/multi-scope usage.
    """
    __tablename__ = "projects"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    framework: Mapped[str | None] = mapped_column(String(100), nullable=True, comment="e.g. ISO 27001, NIS-2")
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    
    # Relationship to Assets (One-to-Many)
    # assets: Mapped[list["Asset"]] = relationship(back_populates="project")
    # Note: Relationship will be defined in Asset model or here with string reference
    # to avoid circular imports. We'll use string reference.
    assets: Mapped[list["Asset"]] = relationship("Asset", back_populates="project", cascade="all, delete-orphan")

    # Linked Standard
    standard_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("standards.id"), nullable=True)
    # standard: Mapped["Standard"] = relationship("Standard") # Avoid circular import if possible or use string
