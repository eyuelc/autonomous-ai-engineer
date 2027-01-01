from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import List

from app.auth import (
    authenticate_user,
    create_access_token,
    get_current_user,
    UserInDB,
)
from app.db import SessionLocal
from app.models import TaskCreate, TaskRead, TaskUpdate, TaskOut
from app.task import (
    create_task,
    delete_task,
    get_task,
    get_tasks,
    update_task,
)

router = APIRouter()


@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/tasks", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
async def create_task_endpoint(
    task_in: TaskCreate,
    current_user: UserInDB = Depends(get_current_user),
):
    return create_task(task_in, current_user)


@router.get("/tasks", response_model=List[TaskOut])
async def read_tasks(
    current_user: UserInDB = Depends(get_current_user),
):
    return get_tasks(current_user)


@router.get("/tasks/{task_id}", response_model=TaskOut)
async def read_task(
    task_id: int,
    current_user: UserInDB = Depends(get_current_user),
):
    task = get_task(task_id, current_user)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.put("/tasks/{task_id}", response_model=TaskOut)
async def update_task_endpoint(
    task_id: int,
    task_in: TaskUpdate,
    current_user: UserInDB = Depends(get_current_user),
):
    task = update_task(task_id, task_in, current_user)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task_endpoint(
    task_id: int,
    current_user: UserInDB = Depends(get_current_user),
):
    success = delete_task(task_id, current_user)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    return

# End of file.