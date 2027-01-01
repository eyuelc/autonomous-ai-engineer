from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from app.db.session import SessionLocal, engine, Base
from app.api.notes import router as notes_router
from app.db.models import Note

app = FastAPI(title="Note-taking API")

app.include_router(notes_router, prefix="/notes", tags=["Notes"])

@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()