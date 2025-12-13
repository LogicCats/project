import os
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from fastapi import FastAPI
from app.config import settings

def setup_tracing(app: FastAPI):
    """Настройка распределенной трассировки с Jaeger"""
    if not settings.enable_tracing:
        return
    
    # Создаем ресурс с атрибутами сервиса
    resource = Resource.create({
        "service.name": "task-service",
        "service.version": "1.0.0",
        "deployment.environment": os.getenv("ENVIRONMENT", "development")
    })
    
    # Устанавливаем провайдер трассировки
    tracer_provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(tracer_provider)
    
    # Настраиваем экспортер в Jaeger
    jaeger_exporter = JaegerExporter(
        agent_host_name=settings.jaeger_agent_host,
        agent_port=settings.jaeger_agent_port,
    )
    
    # Добавляем процессор для пакетной отправки спанов
    span_processor = BatchSpanProcessor(jaeger_exporter)
    tracer_provider.add_span_processor(span_processor)
    
    # Инструментируем FastAPI приложение
    FastAPIInstrumentor.instrument_app(app, tracer_provider=tracer_provider)