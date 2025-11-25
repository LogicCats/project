import pytest
import os
import sys
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base
from app.config import settings

# Используем тестовую базу данных в памяти
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def client():
    # Переопределяем зависимость базы данных для тестов
    def override_get_db():
        try:
            db = TestingSessionLocal()
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    
    # Создаем таблицы
    Base.metadata.create_all(bind=engine)
    
    yield TestClient(app)
    
    # Очищаем таблицы после теста
    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()

class TestTaskIntegration:
    def test_create_and_get_tasks(self, client):
        """Интеграционный тест создания и получения задач"""
        # Создаем задачу
        task_data = {
            "title": "Integration Test Task",
            "description": "This is an integration test task",
            "priority": "HIGH",  # было "high"
            "assignee": "Integration Tester"
        }
        
        response = client.post("/api/tasks", json=task_data)
        assert response.status_code == 200
        task = response.json()
        
        assert task["title"] == task_data["title"]
        assert task["description"] == task_data["description"]
        assert task["priority"] == task_data["priority"]
        assert task["assignee"] == task_data["assignee"]
        assert task["status"] == "OPEN"  # было "open"
        assert "id" in task
        assert "created_at" in task
        assert "updated_at" in task
        
        # Получаем список задач
        response = client.get("/api/tasks")
        assert response.status_code == 200
        tasks = response.json()
        
        assert len(tasks) == 1
        assert tasks[0]["title"] == task_data["title"]

    def test_get_task_by_id(self, client):
        """Интеграционный тест получения задачи по ID"""
        # Создаем задачу
        task_data = {
            "title": "Task for ID Test",
            "priority": "MEDIUM"  # было "medium"
        }
        response = client.post("/api/tasks", json=task_data)
        assert response.status_code == 200
        created_task = response.json()
        task_id = created_task["id"]
        
        # Получаем задачу по ID
        response = client.get(f"/api/tasks/{task_id}")
        assert response.status_code == 200
        task = response.json()
        
        assert task["id"] == task_id
        assert task["title"] == task_data["title"]
        assert task["priority"] == task_data["priority"]

    def test_update_task(self, client):
        """Интеграционный тест обновления задачи"""
        # Создаем задачу
        task_data = {
            "title": "Task to Update",
            "priority": "LOW"  # было "low"
        }
        response = client.post("/api/tasks", json=task_data)
        assert response.status_code == 200
        created_task = response.json()
        task_id = created_task["id"]
        
        # Обновляем задачу
        update_data = {
            "title": "Updated Task",
            "priority": "HIGH"  # было "high"
        }
        response = client.put(f"/api/tasks/{task_id}", json=update_data)
        assert response.status_code == 200
        updated_task = response.json()
        
        assert updated_task["id"] == task_id
        assert updated_task["title"] == update_data["title"]
        assert updated_task["priority"] == update_data["priority"]

    def test_assign_task(self, client):
        """Интеграционный тест назначения задачи"""
        # Создаем задачу
        task_data = {
            "title": "Task to Assign",
            "priority": "MEDIUM"  # было "medium"
        }
        response = client.post("/api/tasks", json=task_data)
        assert response.status_code == 200
        created_task = response.json()
        task_id = created_task["id"]
        
        # Назначаем задачу
        assign_data = {"assignee": "New Assignee"}
        response = client.post(f"/api/tasks/{task_id}/assign", json=assign_data)
        assert response.status_code == 200
        assigned_task = response.json()
        
        assert assigned_task["id"] == task_id
        assert assigned_task["assignee"] == assign_data["assignee"]

    def test_change_task_status(self, client):
        """Интеграционный тест изменения статуса задачи"""
        # Создаем задачу
        task_data = {
            "title": "Task to Change Status",
            "priority": "MEDIUM"  # было "medium"
        }
        response = client.post("/api/tasks", json=task_data)
        assert response.status_code == 200
        created_task = response.json()
        task_id = created_task["id"]
        
        # Меняем статус
        status_data = {"status": "IN_PROGRESS"}  # было "in_progress"
        response = client.post(f"/api/tasks/{task_id}/status", json=status_data)
        assert response.status_code == 200
        updated_task = response.json()
        
        assert updated_task["id"] == task_id
        assert updated_task["status"] == status_data["status"]

    def test_delete_task(self, client):
        """Интеграционный тест удаления задачи"""
        # Создаем задачу
        task_data = {
            "title": "Task to Delete",
            "priority": "MEDIUM"  # было "medium"
        }
        response = client.post("/api/tasks", json=task_data)
        assert response.status_code == 200
        created_task = response.json()
        task_id = created_task["id"]
        
        # Удаляем задачу
        response = client.delete(f"/api/tasks/{task_id}")
        assert response.status_code == 200
        assert response.json()["message"] == "Task deleted successfully"
        
        # Проверяем, что задача удалена
        response = client.get(f"/api/tasks/{task_id}")
        assert response.status_code == 404

    def test_get_nonexistent_task(self, client):
        """Интеграционный тест получения несуществующей задачи"""
        response = client.get("/api/tasks/nonexistent-id")
        assert response.status_code == 404

    def test_create_multiple_tasks(self, client):
        """Интеграционный тест создания нескольких задач"""
        tasks_data = [
            {"title": "Task 1", "priority": "HIGH"},    # было "high"
            {"title": "Task 2", "priority": "MEDIUM"},  # было "medium"
            {"title": "Task 3", "priority": "LOW"}      # было "low"
        ]
        
        for task_data in tasks_data:
            response = client.post("/api/tasks", json=task_data)
            assert response.status_code == 200
        
        # Проверяем, что все задачи созданы
        response = client.get("/api/tasks")
        assert response.status_code == 200
        tasks = response.json()
        assert len(tasks) == 3