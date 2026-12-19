from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from app.cache import (
    get_cached_leads,
    invalidate_leads_cache,
    set_cached_leads,
)
from app.database import get_db
from app.models import Lead

router = APIRouter()


class LeadCreate(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr
    phone: str | None = None
    source: str | None = None
    service_interest: str | None = None


class LeadResponse(BaseModel):
    id: str
    name: str
    email: str
    phone: str | None = None
    source: str | None = None
    service_interest: str | None = None


@router.post("/leads", response_model=LeadResponse, status_code=201)
def create_lead(payload: LeadCreate, db: Annotated[Session, Depends(get_db)]):
    new_lead = Lead(
        name=payload.name,
        email=payload.email,
        phone=payload.phone,
        source=payload.source,
        service_interest=payload.service_interest,
    )
    db.add(new_lead)
    db.commit()
    db.refresh(new_lead)
    # A write invalidates the cached list so the next read is fresh.
    invalidate_leads_cache()
    return LeadResponse(
        id=new_lead.id,
        name=new_lead.name,
        email=new_lead.email,
        phone=new_lead.phone,
        source=new_lead.source,
        service_interest=new_lead.service_interest,
    )

@router.get("/leads", response_model=list[LeadResponse])
def list_leads(
    db: Annotated[Session, Depends(get_db)],
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    # Day 14: paginated. Each page is cached under its own key, and
    # LIMIT/OFFSET are applied in the PostgreSQL query itself, not
    # by fetching the whole table and slicing it in Python.
    cached = get_cached_leads(limit, offset)
    if cached is not None:
        return cached
    leads = (
        db.query(Lead)
        .order_by(Lead.id)
        .offset(offset)
        .limit(limit)
        .all()
    )
    data = [
        LeadResponse(
            id=lead.id,
            name=lead.name,
            email=lead.email,
            phone=lead.phone,
            source=lead.source,
            service_interest=lead.service_interest,
        ).model_dump()
        for lead in leads
    ]
    set_cached_leads(data, limit, offset)
    return data
