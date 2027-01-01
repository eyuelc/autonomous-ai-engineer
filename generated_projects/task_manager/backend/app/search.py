from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app import schemas, models, dependencies
from app.database import get_db

router = APIRouter(
    prefix="/",
    tags=["search"],
    dependencies=[Depends(dependencies.get_current_user)],
)

@router.get("/search", response_model=List[schemas.TaskOut])
def search_tasks(
    query: str = Query(..., min_length=1, max_length=100),
    db: Session = Depends(get_db),
):
    """
    Search tasks by title containing the query string (case-insensitive).
    """
    tasks = (
        db.query(models.Task)
        .filter(models.Task.title.ilike(f"%{query}%"))
        .all()
    )
    if not tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No tasks found matching the search query",
        )
    return tasks

@router.get("/filter", response_model=List[schemas.TaskOut])
def filter_tasks(
    status: bool = Query(..., description="Filter by completion status"),
    db: Session = Depends(get_db),
):
    """
    Filter tasks by their completion status.
    """
    tasks = db.query(models.Task).filter(models.Task.completed == status).all()
    if not tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No tasks found with the specified status",
        )
    return tasks

# End of file.