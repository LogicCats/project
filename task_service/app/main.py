from fastapi import FastAPI
from prometheus_client import Counter, Histogram, Gauge, generate_latest, REGISTRY
from starlette.responses import Response
from starlette.routing import Route
import time
from app.database import create_tables, engine, Base
from app.endpoints.task_router import task_router

app = FastAPI(title="Task Service", version="1.0.0")

# Метрики Prometheus
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP Requests',
    ['method', 'endpoint', 'status']
)

REQUEST_LATENCY = Histogram(
    'http_request_duration_seconds',
    'HTTP Request latency',
    ['method', 'endpoint']
)

ACTIVE_REQUESTS = Gauge(
    'http_active_requests',
    'Active HTTP Requests'
)

DATABASE_CONNECTIONS = Gauge(
    'database_connections',
    'Active database connections'
)

# Middleware для сбора метрик
@app.middleware("http")
async def metrics_middleware(request, call_next):
    ACTIVE_REQUESTS.inc()
    start_time = time.time()
    
    try:
        response = await call_next(request)
        status_code = response.status_code
    except Exception:
        status_code = 500
        raise
    finally:
        ACTIVE_REQUESTS.dec()
        duration = time.time() - start_time
        
        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=request.url.path,
            status=status_code
        ).inc()
        
        REQUEST_LATENCY.labels(
            method=request.method,
            endpoint=request.url.path
        ).observe(duration)
    
    return response

# Эндпоинт для метрик Prometheus
@app.get("/metrics")
async def metrics():
    return Response(generate_latest(REGISTRY), media_type="text/plain")

@app.on_event("startup")
async def startup_event():
    try:
        create_tables()
        print("✅ Database tables created successfully")
    except Exception as e:
        print(f"❌ Error creating tables: {e}")

app.include_router(task_router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "Task Service is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}