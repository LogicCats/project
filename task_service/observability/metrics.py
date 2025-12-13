from prometheus_client import Counter, Histogram, Gauge, generate_latest, REGISTRY
from starlette.responses import Response
from starlette.routing import Route
from fastapi import Request
import time

# Определяем метрики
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

DATABASE_QUERIES = Counter(
    'database_queries_total',
    'Total database queries',
    ['operation', 'table']
)

def metrics_middleware(app):
    """Middleware для сбора метрик"""
    async def middleware(request: Request, call_next):
        # Увеличиваем счетчик активных запросов
        ACTIVE_REQUESTS.inc()
        
        start_time = time.time()
        
        try:
            response = await call_next(request)
            status_code = response.status_code
        except Exception:
            status_code = 500
            raise
        finally:
            # Уменьшаем счетчик активных запросов
            ACTIVE_REQUESTS.dec()
            
            # Записываем метрики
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
    
    return middleware

async def metrics_endpoint(request: Request):
    """Эндпоинт для Prometheus"""
    return Response(generate_latest(REGISTRY), media_type="text/plain")