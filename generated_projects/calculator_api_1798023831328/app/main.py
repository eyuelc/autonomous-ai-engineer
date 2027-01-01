from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
from pathlib import Path
from dotenv import load_dotenv

from app.persistence import models
from app.persistence.database import get_db
from app.api import router as api_router
from app.auth import api_key_header, verify_api_key

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

app = FastAPI(title="Calculator API")

app.include_router(api_router, dependencies=[Depends(verify_api_key)])

@app.on_event("startup")
def on_startup():
    models.Base.metadata.create_all(bind=engine)

@app.on_event("shutdown")
def on_shutdown():
    pass

@app.get("/")
def read_root():
    return {"message": "Welcome to the Calculator API"}

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )