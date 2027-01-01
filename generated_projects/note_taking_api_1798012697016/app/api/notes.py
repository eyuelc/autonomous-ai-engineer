from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from app.db import get_db
from app.db import models
from app.api import schemas

router = APIRouter(prefix="/notes", tags=["notes"])

def get_current_timestamp() -> datetime:
    return datetime.utcnow()

@router.post(
    "/",
    response_model=schemas.NoteRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new note",
)
def create_note(
    note_in: schemas.NoteCreate,
    db: Session = Depends(get_db),
):
    existing = db.query(models.Note).filter(models.Note.title == note_in.title).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Note with this title already exists",
        )
    note = models.Note(
        title=note_in.title,
        content=note_in.content,
        created_at=get_current_timestamp(),
        updated_at=get_current_timestamp(),
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note

@router.get(
    "/{note_id}",
    response_model=schemas.NoteRead,
    summary="Retrieve a note by ID",
)
def read_note(
    note_id: int,
    db: Session = Depends(get_db),
):
    note = db.query(models.Note).filter(models.Note.id == note_id).first()
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found",
        )
    return note

@router.put(
    "/{note_id}",
    response_model=schemas.NoteRead,
    summary="Update an existing note",
)
def update_note(
    note_id: int,
    note_in: schemas.NoteUpdate,
    db: Session = Depends(get_db),
):
    note = db.query(models.Note).filter(models.Note.id == note_id).first()
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found",
        )
    if note_in.title is not None:
        duplicate = (
            db.query(models.Note)
            .filter(models.Note.title == note_in.title, models.Note.id != note_id)
            .first()
        )
        if duplicate:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Another note with this title exists",
            )
        note.title = note_in.title
    if note_in.content is not None:
        note.content = note_in.content
    note.updated_at = get_current_timestamp()
    db.commit()
    db.refresh(note)
    return note

@router.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a note",
)
def delete_note(
    note_id: int,
    db: Session = Depends(get_db),
):
    note = db.query(models.Note).filter(models.Note.id == note_id).first()
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found",
        )
    db.delete(note)
    db.commit()
    return None

@router.get(
    "/",
    response_model=list[schemas.NoteRead],
    summary="List all notes",
)
def list_notes(
    db: Session = Depends(get_db),
):
    notes = db.query(models.Note).all()
    return notes

--- 
# The file assumes the following minimal supporting files exist:

# app/db/session.py:
# from sqlalchemy import create_engine
# from sqlalchemy.orm import sessionmaker
# DATABASE_URL = "sqlite:///./notes.db"
# engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

# app/db/models.py:
# from sqlalchemy import Column, Integer, String, Text, DateTime
# from sqlalchemy.ext.declarative import declarative_base
# Base = declarative_base()
# class Note(Base):
#     __tablename__ = "notes"
#     id = Column(Integer, primary_key=True, index=True)
#     title = Column(String, unique=True, nullable=False, index=True)
#     content = Column(Text, nullable=False)
#     created_at = Column(DateTime, nullable=False)
#     updated_at = Column(DateTime, nullable=False)

# app/api/schemas.py:
# from pydantic import BaseModel, Field
# from typing import Optional
# class NoteBase(BaseModel):
#     title: str = Field(..., max_length=255)
#     content: str
# class NoteCreate(NoteBase):
#     pass
# class NoteUpdate(BaseModel):
#     title: Optional[str] = None
#     content: Optional[str] = None
# class NoteRead(NoteBase):
#     id: int
#     created_at: str
#     updated_at: str
#     class Config:
#         orm_mode = True