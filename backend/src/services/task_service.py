from sqlmodel import Session
from typing import List, Optional
from uuid import UUID
from src.models.task import Task, TaskCreate, TaskUpdate

class TaskService:
    """Service class to handle task operations"""

    def create_task(self, session: Session, task: TaskCreate, user_id: UUID) -> Task:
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

    def get_task(self, session: Session, task_id: UUID, user_id: UUID) -> Optional[Task]:
        return session.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()

    def get_tasks(self, session: Session, user_id: UUID) -> List[Task]:
        return session.query(Task).filter(Task.user_id == user_id).all()

    def update_task(self, session: Session, task_id: UUID, user_id: UUID, task_update: TaskUpdate) -> Optional[Task]:
        db_task = self.get_task(session, task_id, user_id)
        if not db_task:
            return None

        for field, value in task_update.dict(exclude_unset=True).items():
            setattr(db_task, field, value)

        session.add(db_task)
        session.commit()
        session.refresh(db_task)
        return db_task

    def delete_task(self, session: Session, task_id: UUID, user_id: UUID) -> bool:
        db_task = self.get_task(session, task_id, user_id)
        if not db_task:
            return False
        session.delete(db_task)
        session.commit()
        return True

    def get_tasks_by_status(self, session: Session, user_id: UUID, status: str) -> List[Task]:
        query = session.query(Task).filter(Task.user_id == user_id)
        if status == "completed":
            query = query.filter(Task.is_completed == True)
        elif status == "pending":
            query = query.filter(Task.is_completed == False)
        return query.all()

    def search_tasks(self, session: Session, user_id: UUID, search_term: str) -> List[Task]:
        from sqlalchemy import or_
        return session.query(Task).filter(
            Task.user_id == user_id,
            or_(
                Task.title.contains(search_term),
                Task.description.contains(search_term)
            )
        ).all()

    def get_tasks_with_filters(self, session: Session, user_id: UUID, status: Optional[str] = None, search_term: Optional[str] = None) -> List[Task]:
        from sqlalchemy import or_
        query = session.query(Task).filter(Task.user_id == user_id)

        if status == "completed":
            query = query.filter(Task.is_completed == True)
        elif status == "pending":
            query = query.filter(Task.is_completed == False)

        if search_term:
            query = query.filter(
                or_(
                    Task.title.contains(search_term),
                    Task.description.contains(search_term)
                )
            )
        return query.all()

# Global instance
task_service = TaskService()
