from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.note import Note as NoteModel
from app.schemas.note import NoteCreate, NoteResponse

router = APIRouter(prefix="/notes", tags=["notes"])


@router.post(
    "/",
    response_model=NoteResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        status.HTTP_400_BAD_REQUEST: {"description": "Note with this title already exists"},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {"description": "Validation error"},
    },
)
def create_note(
    note_in: NoteCreate,
    db: Session = Depends(get_db),
) -> NoteResponse:
    existing = db.query(NoteModel).filter(NoteModel.title == note_in.title).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A note with this title already exists.",
        )
    note = NoteModel(**note_in.dict())
    db.add(note)
    db.commit()
    db.refresh(note)
    return NoteResponse.from_orm(note)


@router.get(
    "/",
    response_model=List[NoteResponse],
    responses={status.HTTP_200_OK: {"description": "Successful retrieval"}},
)
def read_notes(db: Session = Depends(get_db)) -> List[NoteResponse]:
    notes = db.query(NoteModel).order_by(NoteModel.created_at.desc()).all()
    return [NoteResponse.from_orm(note) for note in notes]


@router.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        status.HTTP_204_NO_CONTENT: {"description": "Note deleted"},
        status.HTTP_404_NOT_FOUND: {"description": "Note not found"},
    },
)
def delete_note(
    note_id: int,
    db: Session = Depends(get_db),
) -> None:
    note = db.query(NoteModel).filter(NoteModel.id == note_id).first()
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found.",
        )
    db.delete(note)
    db.commit()