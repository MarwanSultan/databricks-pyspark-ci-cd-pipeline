"""Seed script to create synthetic data. Uses DATABASE_URL env var. For local quick tests it supports sqlite or Postgres."""
from faker import Faker
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date
from backend.app import models

fake = Faker()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./dev.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine)


def seed_claimants(n: int = 1000):
    session = SessionLocal()
    models.Base.metadata.create_all(bind=engine)
    for i in range(n):
        claimant_id = f"CLMT-{i+1:06d}"
        c = models.Claimant(
            claimant_id=claimant_id,
            first_name=fake.first_name(),
            last_name=fake.last_name(),
            date_of_birth=fake.date_of_birth(minimum_age=18, maximum_age=90),
            address=fake.address(),
            eligibility_status=fake.random_element(elements=("ELIGIBLE","INELIGIBLE","PENDING"))
        )
        session.add(c)
        if (i+1) % 100 == 0:
            session.commit()
    session.commit()
    session.close()


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--claimants", type=int, default=1000)
    args = parser.parse_args()
    seed_claimants(args.claimants)
    print("Seeding complete")
