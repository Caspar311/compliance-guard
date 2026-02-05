#  Copyright (c) 2024. Compliance Guard
#  
#  Permission is hereby granted, free of charge, to any person obtaining a copy
#  of this software and associated documentation files (the "Software"), to deal
#  in the Software without restriction, including without limitation the rights
#  to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
#  copies of the Software, and to permit persons to whom the Software is
#  furnished to do so, subject to the following conditions:
#  
#  The above copyright notice and this permission notice shall be included in all
#  copies or substantial portions of the Software.
#  
#  THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#  IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
#  FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
#  AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
#  LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
#  OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
#  SOFTWARE.

import uuid
from datetime import datetime, timezone
from enum import Enum as PyEnum

from sqlalchemy import DateTime, Enum, String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class CriticalityLevel(str, PyEnum):
    """
    Enum representing the criticality of an asset according to NIS-2 and ISO 27001 standards.

    Values:
        NON_CRITICAL: Systems not essential for business continuity.
        IMPORTANT: Systems that disrupt business but don't stop core operations.
        ESSENTIAL: Critical infrastructure; failure leads to immediate compliance violation or stop of operations.
    """
    NON_CRITICAL = "NON_CRITICAL"
    IMPORTANT = "IMPORTANT"
    ESSENTIAL = "ESSENTIAL"


class Asset(Base):
    """
    Database model representing an IT Asset for Asset Registry.

    This is the foundational entity for compliance tracking. Under NIS-2,
    organizations must maintain a precise inventory of all assets to perform
    risk assessments effectively.
    """
    __tablename__ = "assets"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # NIS-2 Requirement: Assets must be classified by their importance to operations.
    # This field drives the required response times and backup strategies.
    criticality: Mapped[CriticalityLevel] = mapped_column(
        Enum(CriticalityLevel), 
        default=CriticalityLevel.NON_CRITICAL,
        nullable=False
    )
    
    owner: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="Person or department responsible for this asset")
    location: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="Physical or logical location of the asset")
    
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

    # Multi-Project Architecture
    # nullable=True for migration support of existing assets
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("projects.id"), 
        nullable=True,
        index=True
    )

    # Relationship
    project: Mapped["Project"] = relationship("Project", back_populates="assets")
