from sqlalchemy import Column, Integer, String, Date, DateTime, Numeric, ForeignKey, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Claimant(Base):
    __tablename__ = "claimants"

    id = Column(Integer, primary_key=True, index=True)
    claimant_id = Column(String(64), unique=True, index=True, nullable=False)
    first_name = Column(String(128), nullable=False)
    last_name = Column(String(128), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    address = Column(String(512), nullable=True)
    eligibility_status = Column(String(64), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    claims = relationship("Claim", back_populates="claimant")


class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String(64), unique=True, index=True, nullable=False)
    claimant_id = Column(Integer, ForeignKey("claimants.id"), nullable=False)
    claim_type = Column(String(64), nullable=False)
    submission_date = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String(64), nullable=False, default="SUBMITTED")
    requested_amount = Column(Numeric(12, 2), nullable=False)
    approved_amount = Column(Numeric(12, 2), nullable=True)
    priority = Column(String(32), nullable=True)
    processing_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    claimant = relationship("Claimant", back_populates="claims")
