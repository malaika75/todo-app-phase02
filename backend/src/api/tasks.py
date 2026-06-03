from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session
from typing import Any, List
from uuid import UUID

from src.database import get_session
from src.models.task import TaskRead, TaskCreate, TaskUpdate
from src.models.user import User
from src.auth import get_current_user
from src.services.task_service import task_service  # ✅ Updated import
from src.logging_config import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.get("/{user_id}/tasks", response_model=List[TaskRead])
def read_tasks(
    user_id: UUID,
    status: str = Query(None, description="Filter by status: all, completed, pending"),
    search: str = Query(None, description="Search term for title or description"),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> Any:
    if str(current_user.id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access these tasks"
        )

    logger.info(f"Fetching tasks for user: {user_id} with filters - status: {status}, search: {search}")

    tasks = task_service.get_tasks_with_filters(session, user_id, status, search)  # ✅ Use class instance
    return tasks


@router.post("/{user_id}/tasks", response_model=TaskRead)
def create_new_task(
    user_id: UUID,
    task: TaskCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> Any:
    if str(current_user.id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to create tasks for this user"
        )

    logger.info(f"Creating new task for user: {user_id}")
    db_task = task_service.create_task(session, task, user_id)  # ✅ Use class instance
    return db_task


@router.get("/{user_id}/tasks/{id}", response_model=TaskRead)
def read_task(
    user_id: UUID,
    id: UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> Any:
    if str(current_user.id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this task"
        )

    logger.info(f"Fetching task {id} for user: {user_id}")
    task = task_service.get_task(session, id, user_id)  # ✅ Use class instance
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return task


@router.put("/{user_id}/tasks/{id}", response_model=TaskRead)
def update_existing_task(
    user_id: UUID,
    id: UUID,
    task: TaskUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> Any:
    if str(current_user.id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this task"
        )

    logger.info(f"Updating task {id} for user: {user_id}")
    updated_task = task_service.update_task(session, id, user_id, task)  # ✅ Use class instance
    if not updated_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return updated_task


@router.delete("/{user_id}/tasks/{id}")
def delete_existing_task(
    user_id: UUID,
    id: UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> Any:
    if str(current_user.id) != str(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this task"
        )

    logger.info(f"Deleting task {id} for user: {user_id}")
    deleted = task_service.delete_task(session, id, user_id)  # ✅ Use class instance
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return {"message": "Task deleted successfully"}
