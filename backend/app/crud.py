from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from . import models, schemas


def list_applications(
    db: Session,
    status: str | None = None,
    q: str | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[models.Application]:
    stmt = select(models.Application)
    if status:
        stmt = stmt.where(models.Application.status == status)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(
            or_(
                models.Application.company.ilike(like),
                models.Application.role.ilike(like),
                models.Application.location.ilike(like),
            )
        )
    stmt = stmt.order_by(models.Application.id.desc()).offset(skip).limit(limit)
    return list(db.scalars(stmt))


def get_application(db: Session, app_id: int) -> models.Application | None:
    return db.get(models.Application, app_id)


def create_application(db: Session, data: schemas.ApplicationCreate) -> models.Application:
    obj = models.Application(**data.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update_application(
    db: Session,
    obj: models.Application,
    data: schemas.ApplicationCreate | schemas.ApplicationPatch,
    partial: bool = False,
) -> models.Application:
    for field, value in data.model_dump(exclude_unset=partial).items():
        setattr(obj, field, value)
    db.commit()
    db.refresh(obj)
    return obj


def delete_application(db: Session, obj: models.Application) -> None:
    db.delete(obj)
    db.commit()
