from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.DBModule.db import SessionLocal, engine, Base
from app.DBModule.models import User, Task
from app.AuthModule.auth import router as auth_router, get_current_user
from app.TaskModule.tasks import router as task_router

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Task Manager API")

# CORS configuration (adjust origins as needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency to get DB session
def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Include routers
app.include_router(auth_router, tags=["auth"])
app.include_router(task_router, tags=["tasks"])

# Root endpoint
@app.get("/", tags=["root"])
def read_root():
    return {"message": "Welcome to the Task Manager API"}

# Example protected route
@app.get("/users/me", dependencies=[Depends(get_current_user)], tags=["users"])
def read_current_user(current_user: User = Depends(get_current_user)):
    return {"id": current_user.id, "username": current_user.username, "role": current_user.role}