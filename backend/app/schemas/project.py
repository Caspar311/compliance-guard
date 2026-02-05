#  Copyright (c) 2024. Compliance Guard
#  MIT License (see LICENSE)

import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Name of the project")
    description: str | None = Field(None, description="Description of the project scope")
    framework: str | None = Field(None, max_length=100, description="Compliance framework (e.g. ISO 27001)")

class ProjectCreate(ProjectBase):
    pass

class ProjectUpdate(ProjectBase):
    name: str | None = Field(None, min_length=1, max_length=255)

class ProjectRead(ProjectBase):
    id: uuid.UUID
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
