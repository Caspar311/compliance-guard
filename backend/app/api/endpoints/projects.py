#  Copyright (c) 2024. Compliance Guard
#  MIT License (see LICENSE)

import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectRead, ProjectUpdate

router = APIRouter()

@router.post("/", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_in: ProjectCreate,
    session: AsyncSession = Depends(get_db)
) -> Project:
    """
    Create a new compliance project.
    """
    project = Project(**project_in.dict())
    session.add(project)
    await session.commit()
    await session.refresh(project)
    return project

@router.get("/", response_model=List[ProjectRead])
async def read_projects(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_db)
) -> List[Project]:
    """
    List all projects.
    """
    stmt = select(Project).offset(skip).limit(limit)
    result = await session.execute(stmt)
    return list(result.scalars().all())

@router.get("/{id}", response_model=ProjectRead)
async def read_project(
    id: uuid.UUID,
    session: AsyncSession = Depends(get_db)
) -> Project:
    """
    Get a specific project by ID.
    """
    stmt = select(Project).where(Project.id == id)
    result = await session.execute(stmt)
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    return project

@router.put("/{id}", response_model=ProjectRead)
async def update_project(
    id: uuid.UUID,
    project_in: ProjectUpdate,
    session: AsyncSession = Depends(get_db)
) -> Project:
    """
    Update a project key details.
    """
    stmt = select(Project).where(Project.id == id)
    result = await session.execute(stmt)
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    update_data = project_in.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(project, key, value)
    
    session.add(project)
    await session.commit()
    await session.refresh(project)
    return project
