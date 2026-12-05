from sqlalchemy.orm import Session as DbSession

from models.tables import AuditLog


def write_audit(db: DbSession, user_id: int | None, action: str, entity: str,
                entity_id: int | None, old: dict | None = None, new: dict | None = None) -> None:
    db.add(AuditLog(user_id=user_id, action=action, entity=entity, entity_id=entity_id,
                    old_value=old, new_value=new))
