from fastapi import FastAPI
from app.database import create_tables
from app.endpoints.task_router import task_router

# Создаем таблицы при запуске
create_tables()

app = FastAPI(title="Task Service", version="1.0.0")

app.include_router(task_router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "Task Service is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}