import structlog
import logging
import sys
from app.config import settings

def setup_logging():
    """Настройка структурированного логирования в JSON формате"""
    
    # Базовые процессоры structlog
    timestamper = structlog.processors.TimeStamper(fmt="iso")
    
    shared_processors = [
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        timestamper,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]
    
    if settings.log_json_format:
        # JSON формат для продакшена
        processors = shared_processors + [structlog.processors.JSONRenderer()]
    else:
        # Человекочитаемый формат для разработки
        processors = shared_processors + [structlog.dev.ConsoleRenderer()]
    
    # Конфигурируем structlog
    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
    
    # Настраиваем стандартный logging
    logging.basicConfig(
        format="%(message)s" if settings.log_json_format else "%(levelname)s - %(name)s - %(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.log_level.upper()),
    )
    
    # Создаем и возвращаем логгер
    return structlog.get_logger("task-service")