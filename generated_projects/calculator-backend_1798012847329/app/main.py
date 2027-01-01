from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import SessionLocal, engine, Base
from app import models, schemas, crud, routers

app = FastAPI(title="Calculator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables
@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

# Dependency to get DB session
def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Include routers
app.include_router(routers.calculate_router, prefix="/", tags=["calculate"])
app.include_router(routers.history_router, prefix="/", tags=["history"])

# Root endpoint
@app.get("/")
def read_root():
    return {"message": "Calculator API is running."}