from sqlalchemy.orm import Session
from . import models, schemas
from sqlalchemy.exc import NoResultFound


def create_claimant(db: Session, claimant: schemas.ClaimantCreate):
    db_claimant = models.Claimant(
        claimant_id=claimant.claimant_id,
        first_name=claimant.first_name,
        last_name=claimant.last_name,
        date_of_birth=claimant.date_of_birth,
        address=claimant.address,
        eligibility_status=claimant.eligibility_status,
    )
    db.add(db_claimant)
    db.commit()
    db.refresh(db_claimant)
    return db_claimant


def get_claimant_by_claimant_id(db: Session, claimant_id: str):
    return db.query(models.Claimant).filter(models.Claimant.claimant_id == claimant_id).first()


def list_claimants(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Claimant).offset(skip).limit(limit).all()


def create_claim(db: Session, claim: schemas.ClaimCreate):
    claimant = db.query(models.Claimant).filter(models.Claimant.claimant_id == claim.claimant_id).one_or_none()
    if claimant is None:
        raise NoResultFound("Claimant not found")
    db_claim = models.Claim(
        claim_id=claim.claim_id,
        claimant_id=claimant.id,
        claim_type=claim.claim_type,
        requested_amount=claim.requested_amount,
    )
    db.add(db_claim)
    db.commit()
    db.refresh(db_claim)
    return db_claim


def get_claim(db: Session, claim_id: str):
    return db.query(models.Claim).filter(models.Claim.claim_id == claim_id).first()


def list_claims(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Claim).offset(skip).limit(limit).all()
