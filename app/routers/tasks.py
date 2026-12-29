from typing import Any

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.dependencies import CurrentUser, DbSession
from app.models import TaskModel
from app.schemas import Task, TaskCreate, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_own_task_or_404(db: DbSession, task_id: int, user_id: int) -> Any | None:
    """Return the task only if it belongs to the user, otherwise 404."""
    task = db.scalar(
        select(TaskModel).where(TaskModel.id == task_id, TaskModel.owner_id == user_id)
    )
    if task is None:
        # 404 (not 403) so we don't reveal that someone else's task exists
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.get("/", response_model=list[Task])
def list_tasks(
    db: DbSession,
    current_user: CurrentUser,
    completed: bool | None = None,
    skip: int = 0,
    limit: int = 10,
):
    """Return the current user's tasks (filter + pagination)."""
    query = select(TaskModel).where(TaskModel.owner_id == current_user.id)
    if completed is not None:
        query = query.where(TaskModel.completed == completed)
    query = query.order_by(TaskModel.id).offset(skip).limit(limit)
    return db.scalars(query).all()


@router.post("/", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(data: TaskCreate, db: DbSession, current_user: CurrentUser):
    """Create a task owned by the logged-in user."""
    task = TaskModel(**data.model_dump(), owner_id=current_user.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("/{task_id}", response_model=Task)
def get_task(task_id: int, db: DbSession, current_user: CurrentUser):
    """Return one of the current user's tasks."""
    return get_own_task_or_404(db, task_id, current_user.id)


@router.patch("/{task_id}", response_model=Task)
def update_task(task_id: int, data: TaskUpdate, db: DbSession, current_user: CurrentUser):
    """Partially update one of the current user's tasks."""
    task = get_own_task_or_404(db, task_id, current_user.id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: DbSession, current_user: CurrentUser):
    """Delete one of the current user's tasks."""
    task = get_own_task_or_404(db, task_id, current_user.id)
    db.delete(task)
    db.commit()