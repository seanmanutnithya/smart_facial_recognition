from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.academic import AcademicYear, Semester, Subject
from app.models.user import User
from app.schemas.academic import (
    AcademicYearCreate,
    AcademicYearOut,
    SemesterCreate,
    SemesterOut,
    SubjectCreate,
    SubjectOut,
    SubjectUpdate,
)

router = APIRouter(tags=["Subjects & Academic"])


# ==================== Subjects ====================


@router.get("/subjects", response_model=list[SubjectOut])
def list_subjects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Subject]:
    return db.scalars(select(Subject).order_by(Subject.name)).all()


@router.post("/subjects", response_model=SubjectOut, status_code=status.HTTP_201_CREATED)
def create_subject(
    body: SubjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Subject:
    existing = db.scalar(select(Subject).where(Subject.code == body.code))
    if existing:
        raise HTTPException(status_code=409, detail=f"Subject code '{body.code}' exists")
    subject = Subject(**body.model_dump())
    db.add(subject)
    db.commit()
    db.refresh(subject)
    return subject


@router.get("/subjects/{subject_id}", response_model=SubjectOut)
def get_subject(
    subject_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Subject:
    subject = db.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found")
    return subject


@router.put("/subjects/{subject_id}", response_model=SubjectOut)
def update_subject(
    subject_id: int,
    body: SubjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Subject:
    subject = db.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(subject, field, value)
    db.commit()
    db.refresh(subject)
    return subject


@router.delete("/subjects/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(
    subject_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    subject = db.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found")
    db.delete(subject)
    db.commit()


# ==================== Academic Years ====================


@router.get("/academic-years", response_model=list[AcademicYearOut])
def list_academic_years(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[AcademicYear]:
    return db.scalars(select(AcademicYear).order_by(AcademicYear.start_date.desc())).all()


@router.post(
    "/academic-years", response_model=AcademicYearOut, status_code=status.HTTP_201_CREATED
)
def create_academic_year(
    body: AcademicYearCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AcademicYear:
    year = AcademicYear(**body.model_dump())
    db.add(year)
    db.commit()
    db.refresh(year)
    return year


# ==================== Semesters ====================


@router.get("/semesters", response_model=list[SemesterOut])
def list_semesters(
    academic_year_id: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Semester]:
    query = select(Semester)
    if academic_year_id is not None:
        query = query.where(Semester.academic_year_id == academic_year_id)
    return db.scalars(query.order_by(Semester.start_date)).all()


@router.post("/semesters", response_model=SemesterOut, status_code=status.HTTP_201_CREATED)
def create_semester(
    body: SemesterCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Semester:
    year = db.get(AcademicYear, body.academic_year_id)
    if year is None:
        raise HTTPException(status_code=404, detail="Academic year not found")
    semester = Semester(**body.model_dump())
    db.add(semester)
    db.commit()
    db.refresh(semester)
    return semester
