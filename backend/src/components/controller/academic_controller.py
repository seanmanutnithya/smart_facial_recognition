from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.components.models.academic import AcademicYear, Schedule, Semester, Subject
from src.components.validate.academic import (
    AcademicYearCreate,
    SemesterCreate,
    SubjectCreate,
    SubjectUpdate,
)


def _get_subject_or_404(subject_id: int, db: Session) -> Subject:
    subject = db.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found")
    return subject


def list_subjects(db: Session) -> list[Subject]:
    return list(db.scalars(select(Subject).order_by(Subject.name)).all())


def create_subject(body: SubjectCreate, db: Session) -> Subject:
    existing = db.scalar(select(Subject).where(Subject.code == body.code))
    if existing:
        raise HTTPException(status_code=409, detail=f"Subject code '{body.code}' exists")
    subject = Subject(**body.model_dump())
    db.add(subject)
    db.commit()
    db.refresh(subject)
    return subject


def get_subject(subject_id: int, db: Session) -> Subject:
    return _get_subject_or_404(subject_id, db)


def update_subject(subject_id: int, body: SubjectUpdate, db: Session) -> Subject:
    subject = _get_subject_or_404(subject_id, db)
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(subject, field, value)
    db.commit()
    db.refresh(subject)
    return subject


def delete_subject(subject_id: int, db: Session) -> None:
    subject = _get_subject_or_404(subject_id, db)
    has_schedules = (
        db.scalar(select(func.count()).where(Schedule.subject_id == subject_id)) > 0
    )
    if has_schedules:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete subject assigned to existing schedules",
        )
    db.delete(subject)
    db.commit()


def list_academic_years(db: Session) -> list[AcademicYear]:
    return list(db.scalars(select(AcademicYear).order_by(AcademicYear.start_date.desc())).all())


def create_academic_year(body: AcademicYearCreate, db: Session) -> AcademicYear:
    year = AcademicYear(**body.model_dump())
    db.add(year)
    db.commit()
    db.refresh(year)
    return year


def list_semesters(academic_year_id: int | None, db: Session) -> list[Semester]:
    query = select(Semester)
    if academic_year_id is not None:
        query = query.where(Semester.academic_year_id == academic_year_id)
    return list(db.scalars(query.order_by(Semester.start_date)).all())


def create_semester(body: SemesterCreate, db: Session) -> Semester:
    year = db.get(AcademicYear, body.academic_year_id)
    if year is None:
        raise HTTPException(status_code=404, detail="Academic year not found")
    semester = Semester(**body.model_dump())
    db.add(semester)
    db.commit()
    db.refresh(semester)
    return semester
