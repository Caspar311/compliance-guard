#  Copyright (c) 2024. Compliance Guard
#  MIT License (see LICENSE)

import uuid
from datetime import datetime, timezone
from enum import Enum as PyEnum

from sqlalchemy import DateTime, Enum, String, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.asset import Asset

class CheckStatus(str, PyEnum):
    """
    Status of a compliance check against a specific requirement.
    
    Values:
        OPEN: Requirement not yet checked or addressed.
        FULFILLED: Requirement fully met.
        PARTIAL: Requirement partially met.
        RISK_ACCEPTED: Requirement not met, but risk is formally accepted.
    """
    OPEN = "OPEN"
    FULFILLED = "FULFILLED"
    PARTIAL = "PARTIAL"
    RISK_ACCEPTED = "RISK_ACCEPTED"


class Standard(Base):
    """
    Represents a compliance standard (e.g. 'BSI IT-Grundschutz', 'ISO 27001').
    """
    __tablename__ = "standards"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationship to Requirements
    requirements: Mapped[list["Requirement"]] = relationship(back_populates="standard_ref", cascade="all, delete-orphan")


class Requirement(Base):
    """
    Represents a specific compliance requirement from a standard.
    """
    __tablename__ = "requirements"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    # Deprecated string field, replaced by relationship. Keeping for migration safety if needed, 
    # but strictly user asked to 'Füge standard_id als ForeignKey hinzu'.
    # We will make the string field optional or remove logic dependence on it.
    standard: Mapped[str] = mapped_column(String(100), nullable=True, comment="Legacy string field") 
    
    code: Mapped[str] = mapped_column(String(50), nullable=False, index=True, comment="e.g. 'OPS.1.1.3.A1'")
    description: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=True, comment="Classification, e.g., 'Basis', 'Standard'")

    # Link to Standard (New)
    standard_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("standards.id"), nullable=True)
    standard_ref: Mapped["Standard"] = relationship(back_populates="requirements")

    # Relationship to checks (One-to-Many)
    checks: Mapped[list["ComplianceCheck"]] = relationship(back_populates="requirement", cascade="all, delete-orphan")

    # Ensure uniqueness of code per standard
    __table_args__ = (
        UniqueConstraint('standard_id', 'code', name='uq_standard_code'),
    )


class ComplianceCheck(Base):
    """
    Links an Asset to a Requirement and stores the audit result (status).
    """
    __tablename__ = "compliance_checks"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    
    asset_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assets.id"), nullable=False, index=True)
    requirement_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("requirements.id"), nullable=False, index=True)
    
    status: Mapped[CheckStatus] = mapped_column(
        Enum(CheckStatus), 
        default=CheckStatus.OPEN,
        nullable=False
    )
    
    auditor_comment: Mapped[str | None] = mapped_column(Text, nullable=True, comment="Notes from the auditor regarding this check")
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationships
    asset: Mapped["Asset"] = relationship()
    requirement: Mapped["Requirement"] = relationship(back_populates="checks")

    # Constraints
    __table_args__ = (
        UniqueConstraint('asset_id', 'requirement_id', name='uq_asset_requirement_check'),
    )
