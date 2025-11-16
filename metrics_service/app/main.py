from fastapi import FastAPI
from app.database import create_tables
from app.endpoints.metric_router import metric_router

# Создаем таблицы при запуске
create_tables()

app = FastAPI(title="Metrics Service", version="1.0.0")

app.include_router(metric_router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "Metrics Service is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}