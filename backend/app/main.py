import os
from contextlib import asynccontextmanager

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, Response, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import Base, engine, get_db


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)  # use Alembic migrations for real production
    yield


app = FastAPI(title="Job Application Tracker", version="1.0.0", lifespan=lifespan)

origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in origins],
    allow_methods=["*"],
    allow_headers=["*"],
)

router = APIRouter(prefix="/api/applications", tags=["applications"])


def _get_or_404(db: Session, app_id: int) -> models.Application:
    obj = crud.get_application(db, app_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return obj


@router.post("", response_model=schemas.ApplicationOut, status_code=status.HTTP_201_CREATED)
def create(data: schemas.ApplicationCreate, db: Session = Depends(get_db)):
    return crud.create_application(db, data)


@router.get("", response_model=list[schemas.ApplicationOut])
def read_all(
    status: schemas.Status | None = None,
    q: str | None = Query(default=None, description="Search company, role or location"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return crud.list_applications(db, status=status, q=q, skip=skip, limit=limit)


@router.get("/{app_id}", response_model=schemas.ApplicationOut)
def read_one(app_id: int, db: Session = Depends(get_db)):
    return _get_or_404(db, app_id)


@router.put("/{app_id}", response_model=schemas.ApplicationOut)
def replace(app_id: int, data: schemas.ApplicationCreate, db: Session = Depends(get_db)):
    return crud.update_application(db, _get_or_404(db, app_id), data)


@router.patch("/{app_id}", response_model=schemas.ApplicationOut)
def patch(app_id: int, data: schemas.ApplicationPatch, db: Session = Depends(get_db)):
    return crud.update_application(db, _get_or_404(db, app_id), data, partial=True)


@router.delete("/{app_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(app_id: int, db: Session = Depends(get_db)):
    crud.delete_application(db, _get_or_404(db, app_id))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


app.include_router(router)


@app.get("/api/health", tags=["health"])
def health():
    return {"status": "ok"}
