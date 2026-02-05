#  Copyright (c) 2024. Compliance Guard
#  MIT License (see LICENSE)

import uuid
from typing import Optional
from pydantic import BaseModel
from datetime import datetime

from app.models.compliance import CheckStatus

# --- Standard Schemas ---

class StandardBase(BaseModel):
    name: str
    version: str
    description: Optional[str] = None

class StandardCreate(StandardBase):
    pass

class StandardRead(StandardBase):
    id: uuid.UUID

    class Config:
        from_attributes = True

# --- Requirement Schemas ---

class RequirementBase(BaseModel):
    code: str
    description: str
    type: Optional[str] = None
    standard_id: Optional[uuid.UUID] = None # Link

class RequirementCreate(RequirementBase):
    pass

class RequirementRead(RequirementBase):
    id: uuid.UUID

    class Config:
        from_attributes = True


# --- Compliance Check Schemas ---

class ComplianceCheckBase(BaseModel):
    status: CheckStatus = CheckStatus.OPEN
    auditor_comment: Optional[str] = None

class ComplianceCheckCreate(ComplianceCheckBase):
    asset_id: uuid.UUID
    requirement_id: uuid.UUID

class ComplianceCheckUpdate(BaseModel):
    status: Optional[CheckStatus] = None
    auditor_comment: Optional[str] = None

class ComplianceCheckRead(ComplianceCheckBase):
    id: uuid.UUID
    asset_id: uuid.UUID
    requirement_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    # We might want to nest requirement details here given the UI needs
    # but for now keeping it flat as per strict request, potentially expanding later
    # requirement_code: Optional[str] = None 

    class Config:
        from_attributes = True
