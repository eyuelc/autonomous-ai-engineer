from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.auth import get_current_user, UserInDB

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_task_or_404(db: Session, task_id: int, user: UserInDB) -> models.Task:
    task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.user_id == user.id).first()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.post(
    "",
    response_model=schemas.TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
)
def create_task(
    task_in: schemas.TaskCreate,
    db: Session = Depends(get_db),
    current_user: UserInDB = Depends(get_current_user),
):
    task = models.Task(
        user_id=current_user.id,
        title=task_in.title,
        description=task_in.description,
        completed=False,
        created_at=datetime.utcnow(),
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get(
    "",
    response_model=List[schemas.TaskResponse],
    summary="Retrieve all tasks for the current user",
)
def list_tasks(
    db: Session = Depends(get_db),
    current_user: UserInDB = Depends(get_current_user),
):
    tasks = (
        db.query(models.Task)
        .filter(models.Task.user_id == current_user.id)
        .order_by(models.Task.created_at.desc())
        .all()
    )
    return tasks


@router.get(
    "/{task_id}",
    response_model=schemas.TaskResponse,
    summary="Retrieve a specific task",
)
def get_task(
    task_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: UserInDB = Depends(get_current_user),
):
    task = get_task_or_404(db, task_id, current_user)
    return task


@router.put(
    "/{task_id}",
    response_model=schemas.TaskResponse,
    summary="Update a task completely",
)
def update_task(
    task_id: int = Path(..., gt=0),
    task_in: schemas.TaskUpdate,
    db: Session = Depends(get_db),
    current_user: UserInDB = Depends(get_current_user),
):
    task = get_task_or_404(db, task_id, current_user)
    task.title = task_in.title
    task.description = task_in.description
    db.commit()
    db.refresh(task)
    return task


@router.patch(
    "/{task_id}/complete",
    response_model=schemas.TaskResponse,
    summary="Toggle completion status of a task",
)
def toggle_completion(
    task_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: UserInDB = Depends(get_current_user),
):
    task = get_task_or_404(db, task_id, current_user)
    task.completed = not task.completed
    db.commit()
    db.refresh(task)
    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
)
def delete_task(
    task_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: UserInDB = Depends(get_current_user),
):
    task = get_task_or_404(db, task_id, current_user)
    db.delete(task)
    db.commit()
    return


@router.get(
    "/search",
    response_model=List[schemas.TaskResponse],
    summary="Search tasks by title",
)
def search_tasks(
    title: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
    current_user: UserInDB = Depends(get_current_user),
):
    tasks = (
        db.query(models.Task)
        .filter(
            models.Task.user_id == current_user.id,
            models.Task.title.ilike(f"%{title}%"),
        )
        .all()
    )
    return tasks


@router.get(
    "/filter",
    response_model=List[schemas.TaskResponse],
    summary="Filter tasks by completion status",
)
def filter_tasks(
    completed: Optional[bool] = Query(None),
    db: Session = Depends(get_db),
    current_user: UserInDB = Depends(get_current_user),
):
    query = db.query(models.Task).filter(models.Task.user_id == current_user.id)
    if completed is not None:
        query = query.filter(models.Task.completed == completed)
    tasks = query.all()
    return tasks