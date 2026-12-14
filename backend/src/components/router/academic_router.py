from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.components.config.database import get_db
from src.components.controller import academic_controller
from src.components.middleware.auth import get_current_user
from src.components.models.academic import AcademicYear, Semester, Subject
from src.components.models.user import User
from src.components.validate.academic import (
    AcademicYearCreate,
    AcademicYearOut,
    SemesterCreate,
    SemesterOut,
    SubjectCreate,
    SubjectOut,
    SubjectUpdate,
)

router = APIRouter(tags=["Subjects & Academic"])


@router.get("/subjects", response_model=list[SubjectOut])
def list_subjects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Subject]:
    return academic_controller.list_subjects(db)


@router.post("/subjects", response_model=SubjectOut, status_code=status.HTTP_201_CREATED)
def create_subject(
    body: SubjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Subject:
    return academic_controller.create_subject(body, db)


@router.get("/subjects/{subject_id}", response_model=SubjectOut)
def get_subject(
    subject_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Subject:
    return academic_controller.get_subject(subject_id, db)


@router.put("/subjects/{subject_id}", response_model=SubjectOut)
def update_subject(
    subject_id: int,
    body: SubjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Subject:
    return academic_controller.update_subject(subject_id, body, db)


@router.delete("/subjects/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(
    subject_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    academic_controller.delete_subject(subject_id, db)


@router.get("/academic-years", response_model=list[AcademicYearOut])
def list_academic_years(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[AcademicYear]:
    return academic_controller.list_academic_years(db)


@router.post(
    "/academic-years", response_model=AcademicYearOut, status_code=status.HTTP_201_CREATED
)
def create_academic_year(
    body: AcademicYearCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AcademicYear:
    return academic_controller.create_academic_year(body, db)


@router.get("/semesters", response_model=list[SemesterOut])
def list_semesters(
    academic_year_id: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Semester]:
    return academic_controller.list_semesters(academic_year_id, db)


@router.post("/semesters", response_model=SemesterOut, status_code=status.HTTP_201_CREATED)
def create_semester(
    body: SemesterCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Semester:
    return academic_controller.create_semester(body, db)
