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
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from app.models.asset import CriticalityLevel


class AssetBase(BaseModel):
    """
    Base Pydantic model for shared properties of an Asset.
    """
    name: str = Field(..., min_length=1, max_length=255, description="Unique name of the asset")
    description: str | None = Field(None, description="Detailed description of what the asset does")
    criticality: CriticalityLevel = Field(
        default=CriticalityLevel.NON_CRITICAL,
        description="NIS-2 Criticality classification. Determines the required protection level."
    )
    owner: str | None = Field(None, max_length=255, description="Responsible person or department")
    location: str | None = Field(None, max_length=255, description="Physical or logical location")


class AssetCreate(AssetBase):
    """
    Schema for creating a new Asset.
    Requirements: Name is mandatory. Project ID is now required.
    """
    project_id: uuid.UUID = Field(..., description="ID of the project this asset belongs to")


class AssetUpdate(AssetBase):
    """
    Schema for updating an existing Asset.
    All fields are optional.
    """
    name: str | None = Field(None, min_length=1, max_length=255)
    criticality: CriticalityLevel | None = None
    project_id: uuid.UUID | None = Field(None, description="Move asset to another project")


class AssetRead(AssetBase):
    """
    Schema for reading an Asset (Response model).
    Includes database-managed fields like ID and timestamps.
    """
    id: uuid.UUID = Field(..., description="Unique identifier of the asset")
    project_id: uuid.UUID | None = Field(None, description="Project ID (NULL for legacy assets)")
    created_at: datetime = Field(..., description="Timestamp when the asset was registered")
    updated_at: datetime = Field(..., description="Timestamp of the last modification")

    model_config = ConfigDict(from_attributes=True)


class AssetAnalysisRequest(BaseModel):
    """
    Schema for requesting a criticality analysis based on description.
    """
    description: str = Field(..., min_length=1, description="Description of the asset to analyze")
