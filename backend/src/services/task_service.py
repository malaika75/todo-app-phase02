from sqlmodel import Session
from typing import List, Optional
from uuid import UUID
from ..models.task import Task, TaskCreate, TaskUpdate
from ..models.user import User


def create_task(session: Session, task: TaskCreate, user_id: UUID) -> Task:
    """
    Create a new task for a user
    """
    from ..models.task import Task
    db_task = Task(
        title=task.title,
        description=task.description,
        is_completed=task.is_completed,
        user_id=user_id
    )
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task


def get_tasks(session: Session, user_id: UUID) -> List[Task]:
    """
    Get all tasks for a user
    """
    tasks = session.query(Task).filter(Task.user_id == user_id).all()
    return tasks


def get_task(session: Session, task_id: UUID, user_id: UUID) -> Optional[Task]:
    """
    Get a specific task by ID for a user
    """
    task = session.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
    return task


def update_task(session: Session, task_id: UUID, user_id: UUID, task_update: TaskUpdate) -> Optional[Task]:
    """
    Update a specific task by ID for a user
    """
    db_task = session.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
    if not db_task:
        return None

    # Update only the fields that are provided
    for field, value in task_update.dict(exclude_unset=True).items():
        setattr(db_task, field, value)

    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task


def delete_task(session: Session, task_id: UUID, user_id: UUID) -> bool:
    """
    Delete a specific task by ID for a user
    """
    task = session.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
    if not task:
        return False

    session.delete(task)
    session.commit()
    return True


def get_tasks_by_status(session: Session, user_id: UUID, status: str) -> List[Task]:
    """
    Get tasks filtered by status (all, completed, pending)
    """
    query = session.query(Task).filter(Task.user_id == user_id)

    if status == "completed":
        query = query.filter(Task.is_completed == True)
    elif status == "pending":
        query = query.filter(Task.is_completed == False)

    return query.all()


def search_tasks(session: Session, user_id: UUID, search_term: str) -> List[Task]:
    """
    Search tasks by title or description
    """
    from sqlalchemy import or_
    tasks = session.query(Task).filter(
        Task.user_id == user_id,
        or_(
            Task.title.contains(search_term),
            Task.description.contains(search_term)
        )
    ).all()
    return tasks


def get_tasks_with_filters(session: Session, user_id: UUID, status: Optional[str] = None, search_term: Optional[str] = None) -> List[Task]:
    """
    Get tasks with optional status filtering and search term
    """
    query = session.query(Task).filter(Task.user_id == user_id)

    # Apply status filter
    if status == "completed":
        query = query.filter(Task.is_completed == True)
    elif status == "pending":
        query = query.filter(Task.is_completed == False)

    # Apply search filter
    if search_term:
        from sqlalchemy import or_
        query = query.filter(
            or_(
                Task.title.contains(search_term),
                Task.description.contains(search_term)
            )
        )

    return query.all()