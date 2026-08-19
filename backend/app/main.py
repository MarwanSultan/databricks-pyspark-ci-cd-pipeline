import logging
import uuid
import time
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import NoResultFound
from fastapi.responses import JSONResponse

from . import models, schemas, crud
from .database import engine, get_db, DATABASE_URL, SessionLocal

# Create tables if using sqlite dev DB (simple bootstrap)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Federal Benefits Data & AI Quality Platform - API", version="0.1.0")

# simple structured logging
logger = logging.getLogger("federal_platform")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_correlation_id_and_timing(request: Request, call_next):
    correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
    request.state.correlation_id = correlation_id
    start = time.time()
    response = await call_next(request)
    duration = (time.time() - start) * 1000
    logger.info(f"{request.method} {request.url.path} {response.status_code} duration_ms={duration:.2f} correlation_id={correlation_id}")
    response.headers["X-Correlation-ID"] = correlation_id
    return response


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "db": DATABASE_URL}


@app.post("/api/v1/claimants", response_model=schemas.ClaimantRead, status_code=201)
def create_claimant_endpoint(claimant: schemas.ClaimantCreate, db = Depends(get_db)):
    existing = crud.get_claimant_by_claimant_id(db, claimant.claimant_id)
    if existing:
        raise HTTPException(status_code=409, detail="Claimant already exists")
    created = crud.create_claimant(db, claimant)
    return created


@app.get("/api/v1/claimants/{claimant_id}", response_model=schemas.ClaimantRead)
def get_claimant_endpoint(claimant_id: str, db = Depends(get_db)):
    c = crud.get_claimant_by_claimant_id(db, claimant_id)
    if not c:
        raise HTTPException(status_code=404, detail="Claimant not found")
    return c


@app.get("/api/v1/claimants", response_model=list[schemas.ClaimantRead])
def list_claimants_endpoint(skip: int = 0, limit: int = 100, db = Depends(get_db)):
    return crud.list_claimants(db, skip, limit)


@app.post("/api/v1/claims", response_model=schemas.ClaimRead, status_code=201)
def create_claim_endpoint(claim: schemas.ClaimCreate, db = Depends(get_db)):
    try:
        created = crud.create_claim(db, claim)
        return created
    except NoResultFound:
        raise HTTPException(status_code=400, detail="Claimant not found for provided claimant_id")


@app.get("/api/v1/claims/{claim_id}", response_model=schemas.ClaimRead)
def get_claim_endpoint(claim_id: str, db = Depends(get_db)):
    c = crud.get_claim(db, claim_id)
    if not c:
        raise HTTPException(status_code=404, detail="Claim not found")
    return c


@app.get("/api/v1/metrics")
def metrics():
    # Placeholder for future metrics integration
    return {"uptime_seconds": 0, "requests": 0}


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    correlation_id = getattr(request.state, "correlation_id", None)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail, "correlation_id": correlation_id})
