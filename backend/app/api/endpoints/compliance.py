#  Copyright (c) 2024. Compliance Guard
#  MIT License (see LICENSE)

import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.core.database import get_db
from app.models.compliance import Requirement, ComplianceCheck
from app.schemas.compliance import (
    RequirementCreate,
    RequirementRead,
    ComplianceCheckCreate,
    ComplianceCheckRead,
)

router = APIRouter()

# --- Requirements ---

@router.post("/requirements", response_model=RequirementRead, status_code=status.HTTP_201_CREATED)
async def create_requirement(
    requirement_in: RequirementCreate,
    session: AsyncSession = Depends(get_db)
) -> Requirement:
    """
    Create a new compliance requirement (e.g., from a standard catalog).
    """
    requirement = Requirement(**requirement_in.dict())
    session.add(requirement)
    try:
        await session.commit()
        await session.refresh(requirement)
        return requirement
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Requirement with this code already exists."
        )

@router.get("/requirements", response_model=List[RequirementRead])
async def read_requirements(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_db)
) -> List[Requirement]:
    """
    List all compliance requirements.
    """
    stmt = select(Requirement).offset(skip).limit(limit)
    result = await session.execute(stmt)
    return list(result.scalars().all())


# --- Compliance Checks ---

@router.post("/checks", response_model=ComplianceCheckRead, status_code=status.HTTP_201_CREATED)
async def create_check(
    check_in: ComplianceCheckCreate,
    session: AsyncSession = Depends(get_db)
) -> ComplianceCheck:
    """
    Create a new compliance check for an asset against a requirement.
    """
    check = ComplianceCheck(**check_in.dict())
    session.add(check)
    try:
        await session.commit()
        await session.refresh(check)
        return check
    except IntegrityError:
        await session.rollback()
        # Check if it was the unique constraint
        stmt = select(ComplianceCheck).where(
            ComplianceCheck.asset_id == check_in.asset_id,
            ComplianceCheck.requirement_id == check_in.requirement_id
        )
        existing = await session.scalar(stmt)
        if existing:
             raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A check for this asset and requirement already exists."
            )
        raise HTTPException(status_code=400, detail="Integrity error.")

@router.get("/assets/{asset_id}/checks", response_model=List[ComplianceCheckRead])
async def read_asset_checks(
    asset_id: uuid.UUID,
    session: AsyncSession = Depends(get_db)
) -> List[ComplianceCheck]:
    """
    Get all compliance checks for a specific asset.
    """
    stmt = select(ComplianceCheck).where(ComplianceCheck.asset_id == asset_id)
    result = await session.execute(stmt)
    return list(result.scalars().all())
