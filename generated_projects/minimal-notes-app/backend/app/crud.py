from datetime import datetime
from typing import List, Optional

from sqlalchemy.exc import IntegrityError, NoResultFound
from sqlalchemy.orm import Session

from app.database import SessionLocal, Base, engine
from app.database.models import Note


class NotesCRUD:
    def __init__(self, db_session: Optional[Session] = None):
        self.db = db_session or SessionLocal()

    def create_note(self, title: str, content: str) -> Note:
        note = Note(title=title, content=content, created_at=datetime.utcnow())
        self.db.add(note)
        try:
            self.db.commit()
            self.db.refresh(note)
        except IntegrityError as exc:
            self.db.rollback()
            raise ValueError(f"Note with title '{title}' already exists") from exc
        return note

    def get_all_notes(self) -> List[Note]:
        return self.db.query(Note).order_by(Note.created_at.desc()).all()

    def delete_note_by_id(self, note_id: int) -> None:
        note = self.db.query(Note).filter(Note.id == note_id).first()
        if not note:
            raise ValueError(f"Note with id {note_id} does not exist")
        self.db.delete(note)
        self.db.commit()
        return

# Create tables if they do not exist
Base.metadata.create_all(bind=engine)