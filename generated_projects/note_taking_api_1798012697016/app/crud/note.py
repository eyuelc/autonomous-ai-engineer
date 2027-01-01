from datetime import datetime
from typing import List, Optional

from sqlalchemy.orm import Session

from app.db.session import get_session
from app.models.note import Note


class NoteCRUD:
    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _current_time() -> datetime:
        return datetime.utcnow()

    def create_note(self, title: str, content: str) -> Note:
        if not title or not content:
            raise ValueError("Title and content must be provided")

        new_note = Note(
            title=title,
            content=content,
            created_at=self._current_time(),
            updated_at=self._current_time(),
        )
        self.db.add(new_note)
        self.db.commit()
        self.db.refresh(new_note)
        return new_note

    def get_note(self, note_id: int) -> Optional[Note]:
        return self.db.query(Note).filter(Note.id == note_id).first()

    def update_note(self, note_id: int, title: Optional[str] = None, content: Optional[str] = None) -> Optional[Note]:
        note = self.get_note(note_id)
        if not note:
            return None

        if title is not None:
            note.title = title
        if content is not None:
            note.content = content

        note.updated_at = self._current_time()
        self.db.commit()
        self.db.refresh(note)
        return note

    def delete_note(self, note_id: int) -> bool:
        note = self.get_note(note_id)
        if not note:
            return False
        self.db.delete(note)
        self.db.commit()
        return True

    def list_notes(self, skip: int = 0, limit: int = 100) -> List[Note]:
        return self.db.query(Note).offset(skip).limit(limit).all()


def get_note_crud():
    db = get_session()
    try:
        yield NoteCRUD(db)
    finally:
        db.close()