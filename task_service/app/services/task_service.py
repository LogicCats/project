from datetime import datetime
from typing import List, Optional  # Добавляем импорт
from sqlalchemy.orm import Session
from app.models.task import Task, TaskCreate, TaskUpdate, TaskStatus
from app.repositories.task_repo import TaskRepo

class TaskService:
    def __init__(self, db: Session):
        self.task_repo = TaskRepo(db)
    
    def get_tasks(self) -> List[Task]:  # Заменяем list[Task] на List[Task]
        return self.task_repo.get_tasks()
    
    def get_task(self, id: str) -> Task:
        return self.task_repo.get_task_by_id(id)
    
    def create_task(self, task: TaskCreate) -> Task:
        return self.task_repo.create_task(task)
    
    def update_task(self, id: str, task_update: TaskUpdate) -> Task:
        return self.task_repo.update_task(id, task_update)
    
    def delete_task(self, id: str) -> None:
        self.task_repo.delete_task(id)
    
    def assign_task(self, task_id: str, assignee: str) -> Task:
        task_update = TaskUpdate(assignee=assignee)
        return self.task_repo.update_task(task_id, task_update)
    
    def change_status(self, task_id: str, status: TaskStatus) -> Task:
        task_update = TaskUpdate(status=status)
        return self.task_repo.update_task(task_id, task_update)
    
    def set_due_date(self, task_id: str, due_date: datetime) -> Task:
        task_update = TaskUpdate(due_date=due_date)
        return self.task_repo.update_task(task_id, task_update)