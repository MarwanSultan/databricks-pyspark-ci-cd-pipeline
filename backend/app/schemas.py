from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field


class ClaimantCreate(BaseModel):
    claimant_id: str = Field(..., example="CLMT-0001")
    first_name: str
    last_name: str
    date_of_birth: date
    address: Optional[str]
    eligibility_status: Optional[str] = "UNKNOWN"


class ClaimantRead(ClaimantCreate):
    id: int
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True


class ClaimCreate(BaseModel):
    claim_id: str
    claimant_id: str
    claim_type: str
    requested_amount: float


class ClaimRead(ClaimCreate):
    id: int
    status: str
    submission_date: Optional[datetime]

    class Config:
        orm_mode = True
