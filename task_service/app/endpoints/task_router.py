from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.task_service import TaskService
from app.models.task import Task, TaskCreate, TaskUpdate, TaskStatus
import traceback

task_router = APIRouter(prefix="/tasks", tags=["Tasks"])

def get_task_service(db: Session = Depends(get_db)) -> TaskService:
    return TaskService(db)

@task_router.get("/", response_model=list[Task])
def get_tasks(task_service: TaskService = Depends(get_task_service)):
    try:
        return task_service.get_tasks()
    except Exception as e:
        print(f"Error in get_tasks: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@task_router.get("/{task_id}", response_model=Task)
def get_task(task_id: str, task_service: TaskService = Depends(get_task_service)):
    try:
        return task_service.get_task(task_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Task not found")
    except Exception as e:
        print(f"Error in get_task: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@task_router.post("/", response_model=Task)
def create_task(task: TaskCreate, task_service: TaskService = Depends(get_task_service)):
    try:
        print(f"Creating task with data: {task.model_dump()}")
        result = task_service.create_task(task)
        print(f"Task created successfully: {result.id}")
        return result
    except Exception as e:
        print(f"Error in create_task: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@task_router.put("/{task_id}", response_model=Task)
def update_task(task_id: str, task: TaskUpdate, task_service: TaskService = Depends(get_task_service)):
    try:
        return task_service.update_task(task_id, task)
    except KeyError:
        raise HTTPException(status_code=404, detail="Task not found")
    except Exception as e:
        print(f"Error in update_task: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@task_router.delete("/{task_id}")
def delete_task(task_id: str, task_service: TaskService = Depends(get_task_service)):
    try:
        task_service.delete_task(task_id)
        return {"message": "Task deleted successfully"}
    except KeyError:
        raise HTTPException(status_code=404, detail="Task not found")
    except Exception as e:
        print(f"Error in delete_task: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@task_router.post("/{task_id}/assign")
def assign_task(
    task_id: str, 
    assignee: str = Body(embed=True), 
    task_service: TaskService = Depends(get_task_service)
):
    try:
        return task_service.assign_task(task_id, assignee)
    except KeyError:
        raise HTTPException(status_code=404, detail="Task not found")
    except Exception as e:
        print(f"Error in assign_task: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@task_router.post("/{task_id}/status")
def change_status(
    task_id: str, 
    status: TaskStatus = Body(embed=True), 
    task_service: TaskService = Depends(get_task_service)
):
    try:
        return task_service.change_status(task_id, status)
    except KeyError:
        raise HTTPException(status_code=404, detail="Task not found")
    except Exception as e:
        print(f"Error in change_status: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))