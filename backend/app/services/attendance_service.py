from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.academic import GroupMember, Schedule
from app.models.academic import Session as ClassSession
from app.models.attendance import AttendanceRecord, AuditLog
from app.models.person import FaceEmbedding, Person
from app.models.user import User


# Minimum cosine similarity to count as a recognised match (1 - distance).
# 0.70 means the two embeddings must be at least 70% similar.
SIMILARITY_THRESHOLD = 0.70

# Minimum quality score to accept a face embedding.
QUALITY_THRESHOLD = 0.50


class AttendanceService:
    """
    All attendance business rules live here.

    OOP note: keeping rules in a Service class means the API route
    stays thin and the logic can be tested independently.
    """

    def __init__(self, db: Session) -> None:
        self.db = db

    # ------------------------------------------------------------------
    # Face Search
    # ------------------------------------------------------------------

    def find_person_by_embedding(
        self, embedding: list[float]
    ) -> tuple[Person | None, float]:
        """
        Search face_embeddings with pgvector cosine distance.
        Returns (Person, similarity_score) or (None, 0.0).
        """
        from pgvector.sqlalchemy import Vector

        result = self.db.execute(
            select(
                FaceEmbedding.person_id,
                (1 - FaceEmbedding.embedding.cosine_distance(embedding)).label("similarity"),
            )
            .join(Person, Person.id == FaceEmbedding.person_id)
            .where(Person.is_deleted == False)  # noqa: E712
            .order_by(FaceEmbedding.embedding.cosine_distance(embedding))
            .limit(1)
        ).first()

        if result is None or result.similarity < SIMILARITY_THRESHOLD:
            return None, 0.0

        person = self.db.get(Person, result.person_id)
        return person, float(result.similarity)

    # ------------------------------------------------------------------
    # Scan (the main face attendance logic)
    # ------------------------------------------------------------------

    def process_scan(
        self,
        session_id: int,
        embedding: list[float],
        confidence: float,
    ) -> dict[str, Any]:
        """
        Process one face scan attempt for a session.

        Returns a result dict with:
          status   → 'present' | 'late' | 'already_checked_in' |
                     'not_in_session_group' | 'unknown'
          person   → person info dict (or None)
          message  → human-readable description
        """
        session = self.db.get(ClassSession, session_id)
        if session is None:
            return self._result("error", None, "Session not found")
        if session.status == "closed":
            return self._result("error", None, "Session is already closed")

        # 1. Identify the person by face
        person, similarity = self.find_person_by_embedding(embedding)
        if person is None:
            return self._result("unknown", None, "Face not recognised")

        # 2. Check person belongs to the session's group
        schedule = self.db.get(Schedule, session.schedule_id)
        in_group = self.db.scalar(
            select(GroupMember).where(
                GroupMember.group_id == schedule.group_id,
                GroupMember.person_id == person.id,
            )
        )
        if in_group is None:
            return self._result(
                "not_in_session_group",
                self._person_dict(person, similarity),
                f"{person.full_name} is not in this session's group",
            )

        # 3. Check for duplicate scan (already has a face/manual record)
        existing = self.db.scalar(
            select(AttendanceRecord).where(
                AttendanceRecord.session_id == session_id,
                AttendanceRecord.person_id == person.id,
            )
        )
        if existing is not None:
            # Never overwrite a manual edit with a face scan
            return self._result(
                "already_checked_in",
                self._person_dict(person, similarity),
                f"{person.full_name} is already checked in",
            )

        # 4. Determine present vs late using grace period
        from app.core.config import settings
        from datetime import datetime, timezone, timedelta

        now_utc = datetime.now(timezone.utc)
        # Combine today's date with the schedule start_time (treat as local for comparison)
        deadline = datetime.combine(
            session.session_date, schedule.start_time
        ).replace(tzinfo=timezone.utc) + timedelta(minutes=settings.late_grace_minutes)

        attendance_status = "present" if now_utc <= deadline else "late"

        # 5. Create the attendance record
        record = AttendanceRecord(
            session_id=session_id,
            person_id=person.id,
            status=attendance_status,
            checked_in_at=now_utc,
            method="face",
            confidence=confidence,
            changed_by=None,
        )
        self.db.add(record)
        self.db.commit()

        return self._result(
            attendance_status,
            self._person_dict(person, similarity),
            f"{person.full_name} marked as {attendance_status}",
        )

    # ------------------------------------------------------------------
    # Close session → auto-mark absent
    # ------------------------------------------------------------------

    def close_session_and_mark_absent(self, session_id: int) -> dict[str, Any]:
        """
        Close a session and auto-insert 'absent' records for every
        group member who has no attendance record yet.
        """
        session = self.db.get(ClassSession, session_id)
        if session is None:
            return {"error": "Session not found"}
        if session.status == "closed":
            return {"error": "Session already closed"}

        schedule = self.db.get(Schedule, session.schedule_id)

        # Get all group members
        members = self.db.scalars(
            select(GroupMember.person_id).where(
                GroupMember.group_id == schedule.group_id
            )
        ).all()

        # Find who already has a record
        existing_ids = set(
            self.db.scalars(
                select(AttendanceRecord.person_id).where(
                    AttendanceRecord.session_id == session_id
                )
            ).all()
        )

        absent_count = 0
        for pid in members:
            if pid not in existing_ids:
                self.db.add(
                    AttendanceRecord(
                        session_id=session_id,
                        person_id=pid,
                        status="absent",
                        checked_in_at=None,
                        method="auto",
                        confidence=None,
                        changed_by=None,
                    )
                )
                absent_count += 1

        session.status = "closed"
        self.db.commit()
        return {"closed": True, "auto_absent_count": absent_count}

    # ------------------------------------------------------------------
    # Manual toggle
    # ------------------------------------------------------------------

    def manual_update_attendance(
        self,
        record_id: int,
        new_status: str,
        changed_by_user: User,
    ) -> AttendanceRecord | None:
        """
        Manually change an attendance status and write an audit log entry.
        """
        record = self.db.get(AttendanceRecord, record_id)
        if record is None:
            return None

        old_value = {"status": record.status, "method": record.method}
        record.status = new_status
        record.method = "manual"
        record.changed_by = changed_by_user.id

        new_value = {"status": new_status, "method": "manual"}

        self.db.add(
            AuditLog(
                user_id=changed_by_user.id,
                action="update_attendance",
                entity="attendance_records",
                entity_id=record_id,
                old_value=old_value,
                new_value=new_value,
            )
        )
        self.db.commit()
        self.db.refresh(record)
        return record

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _result(status: str, person: dict | None, message: str) -> dict[str, Any]:
        return {"status": status, "person": person, "message": message}

    @staticmethod
    def _person_dict(person: Person, similarity: float) -> dict[str, Any]:
        return {
            "id": person.id,
            "code": person.code,
            "full_name": person.full_name,
            "similarity": round(similarity, 4),
        }
