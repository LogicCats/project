from opentelemetry import trace
from app.observability.logging import setup_logging
from fastapi import Request, Depends
import structlog

# Инициализируем логгер
logger = setup_logging()

def get_logger():
    """Зависимость для получения логгера с контекстом запроса"""
    return logger

def get_tracer():
    """Зависимость для получения трассировщика"""
    return trace.get_tracer(__name__)

async def get_request_context(request: Request):
    """Извлекаем контекст запроса для логирования и трассировки"""
    trace_id = None
    span_id = None
    
    current_span = trace.get_current_span()
    if current_span:
        span_context = current_span.get_span_context()
        trace_id = format(span_context.trace_id, '032x') if span_context.trace_id else None
        span_id = format(span_context.span_id, '016x') if span_context.span_id else None
    
    return {
        "trace_id": trace_id,
        "span_id": span_id,
        "method": request.method,
        "url": str(request.url),
        "client_host": request.client.host if request.client else None,
    }