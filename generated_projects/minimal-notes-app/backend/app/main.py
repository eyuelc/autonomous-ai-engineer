from fastapi import FastAPI

from backend.router import notes_router
from backend.database import SessionLocal, engine, Base


app = FastAPI(title="Notes API")


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


app.include_router(notes_router)