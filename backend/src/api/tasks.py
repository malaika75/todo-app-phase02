from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session
from typing import Any, List
from uuid import UUID
from ..database import get_session
from ..models.task import Task, TaskCreate, TaskRead, TaskUpdate
from ..models.user import User
from ..auth import get_current_user
from ..services.task_service import create_task, get_tasks, get_task, update_task, delete_task, get_tasks_with_filters
from ..logging_config import get_logger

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

    # Use the enhanced function with filters
    tasks = get_tasks_with_filters(session, user_id, status, search)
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
    db_task = create_task(session, task, user_id)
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
    task = get_task(session, id, user_id)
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
    updated_task = update_task(session, id, user_id, task)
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
    deleted = delete_task(session, id, user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return {"message": "Task deleted successfully"}