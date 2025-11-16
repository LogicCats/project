# Микросервисная система: Task Service и Metrics Service

## Описание
Система состоит из двух микросервисов:
- **Task Service** (порт 8000) - управление задачами
- **Metrics Service** (порт 8001) - работа с метриками и отчетами

## Запуск в PyCharm

### Предварительные требования
- Python 3.10+
- PyCharm
- Установленные зависимости из requirements.txt

# Микросервисная система: Task Service и Metrics Service

## Обновления
- Добавлена реальная работа с SQLite базой данных
- Используется SQLAlchemy ORM для работы с БД
- Автоматическое создание таблиц при запуске
- Сохранение данных между перезапусками

## Запуск в PyCharm

### Task Service
1. Откройте папку `task_service` в PyCharm
2. Создайте виртуальное окружение и установите зависимости
3. Создайте файл `.env`:
   ```env
   DATABASE_URL=sqlite:///./tasks.db
   AMQP_URL=amqp://guest:guest@localhost:5672/

## Запуск в веб

Task Service Swagger UI: http://localhost:8000/docs

Metrics Service Swagger UI: http://localhost:8001/docs

RabbitMQ UI: http://localhost:15672/#/
