from fastapi import FastAPI
from app.database import create_tables
from app.endpoints.task_router import task_router
from app.database import engine, Base
from app.models import task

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

@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)