from datetime import datetime
from typing import List
from sqlalchemy.orm import Session
from app.schemas.task_sql import TaskSQL
from app.models.task import Task, TaskCreate, TaskUpdate

class TaskRepo:
    def __init__(self, db: Session):
        self.db = db
    
    def get_tasks(self) -> List[Task]:
        try:
            db_tasks = self.db.query(TaskSQL).all()
            return [Task.model_validate({
                'id': str(task.id),
                'title': task.title,
                'description': task.description,
                'status': task.status.value,
                'priority': task.priority.value,
                'assignee': task.assignee,
                'due_date': task.due_date,
                'created_at': task.created_at,
                'updated_at': task.updated_at
            }) for task in db_tasks]
        except Exception as e:
            print(f"Error getting tasks: {e}")
            return []
    
    def get_task_by_id(self, id: str) -> Task:
        db_task = self.db.query(TaskSQL).filter(TaskSQL.id == id).first()
        if not db_task:
            raise KeyError(f"Task with id={id} not found")
        
        return Task.model_validate({
            'id': str(db_task.id),
            'title': db_task.title,
            'description': db_task.description,
            'status': db_task.status.value,
            'priority': db_task.priority.value,
            'assignee': db_task.assignee,
            'due_date': db_task.due_date,
            'created_at': db_task.created_at,
            'updated_at': db_task.updated_at
        })
    
    def create_task(self, task: TaskCreate) -> Task:
        try:
            db_task = TaskSQL(
                title=task.title,
                description=task.description,
                status=task.status,
                priority=task.priority,
                assignee=task.assignee,
                due_date=task.due_date
            )
            self.db.add(db_task)
            self.db.commit()
            self.db.refresh(db_task)
            
            return Task.model_validate({
                'id': str(db_task.id),
                'title': db_task.title,
                'description': db_task.description,
                'status': db_task.status.value,
                'priority': db_task.priority.value,
                'assignee': db_task.assignee,
                'due_date': db_task.due_date,
                'created_at': db_task.created_at,
                'updated_at': db_task.updated_at
            })
        except Exception as e:
            self.db.rollback()
            print(f"Error creating task: {e}")
            raise
    
    def update_task(self, id: str, task_update: TaskUpdate) -> Task:
        db_task = self.db.query(TaskSQL).filter(TaskSQL.id == id).first()
        if not db_task:
            raise KeyError(f"Task with id={id} not found")
        
        update_data = task_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_task, field, value)
        
        self.db.commit()
        self.db.refresh(db_task)
        
        return Task.model_validate({
            'id': str(db_task.id),
            'title': db_task.title,
            'description': db_task.description,
            'status': db_task.status.value,
            'priority': db_task.priority.value,
            'assignee': db_task.assignee,
            'due_date': db_task.due_date,
            'created_at': db_task.created_at,
            'updated_at': db_task.updated_at
        })
    
    def delete_task(self, id: str) -> None:
        db_task = self.db.query(TaskSQL).filter(TaskSQL.id == id).first()
        if not db_task:
            raise KeyError(f"Task with id={id} not found")
        
        self.db.delete(db_task)
        self.db.commit()