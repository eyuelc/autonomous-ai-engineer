from sqlalchemy.orm import Session
from sqlalchemy.exc import NoResultFound

from . import models, schemas, database
from .auth import get_password_hash, verify_password
from datetime import datetime


def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_user(db: Session, user_in: schemas.UserCreate):
    hashed_password = get_password_hash(user_in.password)
    db_user = models.User(
        username=user_in.username,
        password_hash=hashed_password,
        role=user_in.role,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()


def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def create_task(db: Session, task_in: schemas.TaskCreate, user_id: int):
    db_task = models.Task(
        user_id=user_id,
        title=task_in.title,
        description=task_in.description,
        completed=False,
        created_at=datetime.utcnow(),
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


def get_task(db: Session, task_id: int):
    return db.query(models.Task).filter(models.Task.id == task_id).first()


def get_tasks(db: Session, skip: int = 0, limit: int = 100, user_id: int = None):
    query = db.query(models.Task)
    if user_id is not None:
        query = query.filter(models.Task.user_id == user_id)
    return query.offset(skip).limit(limit).all()


def update_task(db: Session, task_id: int, task_in: schemas.TaskUpdate):
    task = get_task(db, task_id)
    if not task:
        return None
    if task_in.title is not None:
        task.title = task_in.title
    if task_in.description is not None:
        task.description = task_in.description
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int):
    task = get_task(db, task_id)
    if not task:
        return None
    db.delete(task)
    db.commit()
    return task


def toggle_completion(db: Session, task_id: int):
    task = get_task(db, task_id)
    if not task:
        return None
    task.completed = not task.completed
    db.commit()
    db.refresh(task)
    return task


def search_tasks(db: Session, query: str, user_id: int = None):
    stmt = db.query(models.Task).filter(models.Task.title.ilike(f"%{query}%"))
    if user_id is not None:
        stmt = stmt.filter(models.Task.user_id == user_id)
    return stmt.all()


def filter_tasks(db: Session, completed: bool, user_id: int = None):
    stmt = db.query(models.Task).filter(models.Task.completed == completed)
    if user_id is not None:
        stmt = stmt.filter(models.Task.user_id == user_id)
    return stmt.all()