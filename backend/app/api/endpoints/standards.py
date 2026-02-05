#  Copyright (c) 2024. Compliance Guard
#  MIT License (see LICENSE)

import uuid
import csv
import io
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.core.database import get_db
from app.models.compliance import Standard, Requirement
from app.schemas.compliance import StandardCreate, StandardRead, RequirementRead

router = APIRouter()

@router.post("/", response_model=StandardRead, status_code=status.HTTP_201_CREATED)
async def create_standard(
    standard_in: StandardCreate,
    session: AsyncSession = Depends(get_db)
) -> Standard:
    """
    Create a new compliance standard manually.
    """
    standard = Standard(**standard_in.dict())
    session.add(standard)
    await session.commit()
    await session.refresh(standard)
    return standard

@router.get("/", response_model=List[StandardRead])
async def read_standards(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_db)
) -> List[Standard]:
    """
    List all available standards.
    """
    stmt = select(Standard).offset(skip).limit(limit)
    result = await session.execute(stmt)
    return list(result.scalars().all())

@router.post("/import", status_code=status.HTTP_201_CREATED)
async def import_standard_csv(
    file: UploadFile = File(...),
    name: str = "Imported Standard",
    version: str = "1.0",
    session: AsyncSession = Depends(get_db)
):
    """
    Lastenheft Import: Accepts CSV in BSI format.
    Columns expected: 'Baustein', 'Anforderung', 'Anforderungstext'
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files allowed")

    # Create the Standard container first
    standard = Standard(name=name, version=version, description="Imported via CSV")
    session.add(standard)
    await session.flush() # Get ID

    content = await file.read()
    # Handle BOM and decoding
    try:
        decoded_content = content.decode('utf-8-sig')
    except UnicodeDecodeError:
        decoded_content = content.decode('latin-1')

    # Read line by line to find header
    lines = decoded_content.splitlines()
    header_row_index = -1
    
    # Heuristic: Find row with "Baustein" and "Anforderung"
    for i, line in enumerate(lines):
        if "Baustein" in line and "Anforderung" in line:
            header_row_index = i
            break
            
    if header_row_index == -1:
         raise HTTPException(status_code=400, detail="Could not find header row with 'Baustein' and 'Anforderung'")

    # Create CSV reader starting from header row
    # We rejoin from header row onwards to pass to csv.reader
    remaining_content = "\n".join(lines[header_row_index:])
    csv_reader = csv.reader(io.StringIO(remaining_content), delimiter=';') # Try semicolon first for German CSVs
    
    headers = next(csv_reader, None)
    if not headers:
        raise HTTPException(status_code=400, detail="Empty CSV content after header")
        
    # Check if we need to switch delimiter (if everything is in one column)
    if len(headers) == 1 and ',' in headers[0]:
        # Reset and try comma
        csv_reader = csv.reader(io.StringIO(remaining_content), delimiter=',')
        headers = next(csv_reader, None)

    # Normalize headers
    headers = [h.strip() for h in headers]
    
    try:
        idx_baustein = -1
        idx_anforderung = -1
        idx_text = -1
        idx_type = -1
        
        # Mapping logic (Case insensitive)
        for i, h in enumerate(headers):
            h_lower = h.lower()
            if 'baustein' in h_lower: idx_baustein = i
            if 'anforderung' in h_lower and 'text' not in h_lower and 'typ' not in h_lower: idx_anforderung = i
            if 'anforderungstext' in h_lower or ('text' in h_lower and 'anforderung' in h_lower): idx_text = i
            if 'anforderungstyp' in h_lower or 'typ' in h_lower: idx_type = i

        count = 0
        existing_codes = set() # To prevent duplicates within this import

        for row in csv_reader:
            if not row or len(row) < 2: continue
            
            # Safe access
            def get_col(idx): return row[idx].strip() if idx != -1 and idx < len(row) else ""
            
            baustein = get_col(idx_baustein)
            anforderung = get_col(idx_anforderung)
            text = get_col(idx_text)
            req_type = get_col(idx_type) or "Standard"
            
            # Construct Code
            if baustein and anforderung:
                code = f"{baustein}.{anforderung}"
            elif baustein:
                code = baustein
            else:
                code = f"ROW-{count}" # Fallback
            
            if code in existing_codes:
                continue
            existing_codes.add(code)

            req = Requirement(
                standard_id=standard.id,
                code=code,
                description=text or "No description",
                type=req_type
            )
            session.add(req)
            count += 1

        await session.commit()
        return {"message": f"Successfully imported {count} requirements into standard '{name}'"}

    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=400, detail=f"Import failed: {str(e)}")
