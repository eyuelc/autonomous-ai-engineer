from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from .database import SessionLocal, engine, Base
from .models import User, Task
from .api.auth import router as auth_router
from .api.task import router as task_router
from .api.search import router as search_router
from .auth import get_current_user, get_current_active_user

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Task Manager API")

app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(task_router, prefix="/tasks", tags=["tasks"])
app.include_router(search_router, prefix="/search", tags=["search"])

@app.on_event("startup")
async def startup_event():
    # Any startup tasks can be added here
    pass

@app.on_event("shutdown")
async def shutdown_event():
    # Any cleanup tasks can be added here
    pass

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Global error handler for validation errors
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return fastapi.responses.JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )