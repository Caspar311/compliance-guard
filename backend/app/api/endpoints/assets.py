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
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.asset import Asset
from app.schemas.asset import AssetCreate, AssetRead, AssetUpdate, AssetAnalysisRequest
from app.services.analyzer import ComplianceAnalyzer

router = APIRouter()


@router.post("/", response_model=AssetRead, status_code=status.HTTP_201_CREATED)
async def create_asset(
    asset_in: AssetCreate,
    session: AsyncSession = Depends(get_db)
) -> Asset:
    """
    Create a new asset in the registry.
    """
    asset = Asset(**asset_in.dict())
    session.add(asset)
    await session.commit()
    await session.refresh(asset)
    return asset


@router.get("/", response_model=List[AssetRead])
async def read_assets(
    skip: int = 0,
    limit: int = 100,
    project_id: Optional[uuid.UUID] = None,
    session: AsyncSession = Depends(get_db)
) -> List[Asset]:
    """
    List all assets, optionally filtered by project_id.
    """
    query = select(Asset).offset(skip).limit(limit)
    
    if project_id:
        query = query.where(Asset.project_id == project_id)
        
    result = await session.execute(query)
    assets = result.scalars().all()
    return list(assets)


@router.get("/{id}", response_model=AssetRead)
async def read_asset(
    id: uuid.UUID,
    session: AsyncSession = Depends(get_db)
) -> Asset:
    """
    Retrieve a specific asset by its UUID.
    """
    stmt = select(Asset).where(Asset.id == id)
    result = await session.execute(stmt)
    asset = result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    return asset


@router.put("/{id}", response_model=AssetRead)
async def update_asset(
    id: uuid.UUID,
    asset_update: AssetUpdate,
    session: AsyncSession = Depends(get_db)
) -> Asset:
    """
    Update an existing asset.
    """
    stmt = select(Asset).where(Asset.id == id)
    result = await session.execute(stmt)
    asset = result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    update_data = asset_update.dict(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(asset, field, value)
    
    session.add(asset)
    await session.commit()
    await session.refresh(asset)
    return asset


@router.post("/suggest-criticality", response_model=str)
async def suggest_criticality(
    analysis_request: AssetAnalysisRequest,
    analyzer: ComplianceAnalyzer = Depends()
) -> str:
    """
    Analyze the asset description and suggest a NIS-2 criticality level.
    """
    return analyzer.assess_criticality(analysis_request.description).value


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_asset(
    id: uuid.UUID,
    session: AsyncSession = Depends(get_db)
) -> None:
    """
    Delete an asset by ID.
    """
    stmt = select(Asset).where(Asset.id == id)
    result = await session.execute(stmt)
    asset = result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    await session.delete(asset)
    await session.commit()


@router.get("/{id}/compliance-status", response_model=List[dict])
async def get_asset_compliance_status(
    id: uuid.UUID,
    session: AsyncSession = Depends(get_db)
):
    """
    Get the compliance status of an asset against its project's standard.
    Returns a list of requirements with their status for this asset.
    """
    # 1. Get Asset with Project
    from app.models.project import Project
    stmt = select(Asset).where(Asset.id == id)
    result = await session.execute(stmt)
    asset = result.scalar_one_or_none()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
        
    if not asset.project_id:
        return [] # No project, no standard
        
    # 2. Get Project and Standard
    stmt_proj = select(Project).where(Project.id == asset.project_id)
    result_proj = await session.execute(stmt_proj)
    project = result_proj.scalar_one_or_none()
    
    if not project or not project.standard_id:
        return [] # No standard assigned
        
    # 3. Get All Requirements for the Standard
    from app.models.compliance import Requirement
    stmt_reqs = select(Requirement).where(Requirement.standard_id == project.standard_id)
    result_reqs = await session.execute(stmt_reqs)
    requirements = result_reqs.scalars().all()
    
    # 4. Get Existing Compliance Checks for this Asset
    from app.models.compliance import ComplianceCheck
    stmt_checks = select(ComplianceCheck).where(ComplianceCheck.asset_id == id)
    result_checks = await session.execute(stmt_checks)
    checks = result_checks.scalars().all()
    
    # Map checks by requirement_id for O(1) lookup
    checks_map = {check.requirement_id: check for check in checks}
    
    # 5. Merge and Build Response
    response = []
    for req in requirements:
        check = checks_map.get(req.id)
        status = check.status if check else "OPEN"
        comment = check.comment if check else None
        
        response.append({
            "id": str(req.id),
            "code": req.code,
            "description": req.description,
            "status": status,
            "comment": comment
        })
        
    # Sort by code
    response.sort(key=lambda x: x["code"])
    
    return response
