from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import QueuePool
from app.config import settings
import opentelemetry
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor

# Создаем движок с пулом соединений для MySQL
engine = create_engine(
    settings.database_url,
    poolclass=QueuePool,
    pool_size=10,            # Максимальное количество соединений в пуле
    max_overflow=20,         # Дополнительные соединения сверх pool_size
    pool_pre_ping=True,      # Проверка активности соединения перед использованием
    pool_recycle=3600,       # Пересоздавать соединения каждый час (во избежание таймаута MySQL)
    echo=False               # Не логировать SQL (включить для отладки)
)

# Инструментируем SQLAlchemy для трассировки
if settings.enable_tracing:
    SQLAlchemyInstrumentor().instrument(
        engine=engine,
        enable_commenter=True  # Добавляет комментарии с trace_id в SQL запросы
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
        db.commit()  # Явный коммит после успешного выполнения
    except Exception as e:
        db.rollback()  # Откат при ошибке
        raise
    finally:
        db.close()


def create_tables():
    from app.schemas.task_sql import TaskSQL  # Импортируем модель, чтобы она зарегистрировалась
    Base.metadata.create_all(bind=engine)
    print(f"✅ Tables created successfully")