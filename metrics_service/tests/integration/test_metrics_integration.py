import pytest
import os
import sys
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import json
from datetime import datetime

# Добавляем путь к корню проекта для импорта app
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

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
    
    # Создаем директорию для отчетов
    os.makedirs("./test_reports", exist_ok=True)
    
    # Временно меняем путь для отчетов
    original_path = settings.report_storage_path
    settings.report_storage_path = "./test_reports"
    
    yield TestClient(app)
    
    # Очищаем таблицы после теста
    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()
    
    # Восстанавливаем оригинальный путь
    settings.report_storage_path = original_path
    
    # Удаляем тестовые отчеты
    import shutil
    if os.path.exists("./test_reports"):
        shutil.rmtree("./test_reports")

class TestMetricsIntegration:
    def test_create_and_get_metrics(self, client):
        """Интеграционный тест создания и получения метрик"""
        # Создаем метрику
        metric_data = {
            "name": "integration_test_metric",
            "value": 99.9,
            "tags": {
                "environment": "integration",
                "service": "test"
            }
        }
        
        response = client.post("/api/metrics", json=metric_data)
        assert response.status_code == 200
        metric = response.json()
        
        assert metric["name"] == metric_data["name"]
        assert metric["value"] == metric_data["value"]
        assert metric["tags"] == metric_data["tags"]
        assert "id" in metric
        assert "timestamp" in metric
        
        # Получаем список метрик
        response = client.get("/api/metrics")
        assert response.status_code == 200
        metrics = response.json()
        
        assert len(metrics) == 1
        assert metrics[0]["name"] == metric_data["name"]

    def test_get_metrics_with_filters(self, client):
        """Интеграционный тест получения метрик с фильтрами"""
        # Создаем несколько метрик
        metrics_data = [
            {"name": "response_time", "value": 150.5, "tags": {"service": "api"}},
            {"name": "error_rate", "value": 0.1, "tags": {"service": "api"}},
            {"name": "response_time", "value": 200.0, "tags": {"service": "web"}}
        ]
        
        for metric_data in metrics_data:
            response = client.post("/api/metrics", json=metric_data)
            assert response.status_code == 200
        
        # Фильтруем по имени
        response = client.get("/api/metrics?name=response_time")
        assert response.status_code == 200
        metrics = response.json()
        assert len(metrics) == 2
        assert all(metric["name"] == "response_time" for metric in metrics)
        
        # Фильтруем по тегам (будет фильтроваться в памяти)
        response = client.get("/api/metrics")
        metrics = response.json()
        api_metrics = [m for m in metrics if m["tags"].get("service") == "api"]
        assert len(api_metrics) == 2

    def test_create_minimal_metric(self, client):
        """Интеграционный тест создания минимальной метрики"""
        metric_data = {
            "name": "minimal_metric",
            "value": 42.0
        }
        
        response = client.post("/api/metrics", json=metric_data)
        assert response.status_code == 200
        metric = response.json()
        
        assert metric["name"] == metric_data["name"]
        assert metric["value"] == metric_data["value"]
        assert metric["tags"] == {}

    def test_create_and_get_report(self, client):
        """Интеграционный тест создания и получения отчета"""
        # Сначала создаем метрики
        metrics_data = [
            {"name": "report_test", "value": 10.0, "tags": {"type": "test"}},
            {"name": "report_test", "value": 20.0, "tags": {"type": "test"}}
        ]
        
        for metric_data in metrics_data:
            response = client.post("/api/metrics", json=metric_data)
            assert response.status_code == 200
        
        # Создаем отчет
        report_data = {
            "name": "Integration Test Report",
            "filters": {
                "name": "report_test",
                "tags": {"type": "test"}
            }
        }
        
        response = client.post("/api/metrics/reports", json=report_data)
        assert response.status_code == 200
        report = response.json()
        
        assert report["name"] == report_data["name"]
        assert "id" in report
        assert "file_path" in report
        assert "created_at" in report
        
        # Получаем список отчетов
        response = client.get("/api/metrics/reports")
        assert response.status_code == 200
        reports = response.json()
        
        assert len(reports) == 1
        assert reports[0]["name"] == report_data["name"]

    def test_get_report_content(self, client):
        """Интеграционный тест получения содержимого отчета"""
        # Создаем метрику
        metric_data = {"name": "content_test", "value": 100.0}
        response = client.post("/api/metrics", json=metric_data)
        assert response.status_code == 200
        
        # Создаем отчет
        report_data = {
            "name": "Content Test Report",
            "filters": {"name": "content_test"}
        }
        response = client.post("/api/metrics/reports", json=report_data)
        assert response.status_code == 200
        report = response.json()
        report_id = report["id"]
        
        # Получаем содержимое отчета
        response = client.get(f"/api/metrics/reports/{report_id}")
        assert response.status_code == 200
        content = response.text
        
        assert "Content Test Report" in content
        assert "content_test" in content

    def test_delete_report(self, client):
        """Интеграционный тест удаления отчета"""
        # Создаем отчет
        report_data = {
            "name": "Report to Delete",
            "filters": {"name": "test"}
        }
        response = client.post("/api/metrics/reports", json=report_data)
        assert response.status_code == 200
        report = response.json()
        report_id = report["id"]
        
        # Удаляем отчет
        response = client.delete(f"/api/metrics/reports/{report_id}")
        assert response.status_code == 200
        assert response.json()["message"] == "Report deleted successfully"
        
        # Проверяем, что отчет удален из списка
        response = client.get("/api/metrics/reports")
        assert response.status_code == 200
        reports = response.json()
        assert len(reports) == 0

    def test_get_nonexistent_report(self, client):
        """Интеграционный тест получения несуществующего отчета"""
        response = client.get("/api/metrics/reports/nonexistent-id")
        assert response.status_code == 404

    def test_create_multiple_reports(self, client):
        """Интеграционный тест создания нескольких отчетов"""
        # Создаем метрики
        metric_data = {"name": "multi_report_test", "value": 50.0}
        response = client.post("/api/metrics", json=metric_data)
        assert response.status_code == 200
        
        # Создаем несколько отчетов
        reports_data = [
            {"name": "Report 1", "filters": {"name": "multi_report_test"}},
            {"name": "Report 2", "filters": {"name": "multi_report_test"}},
            {"name": "Report 3", "filters": {"name": "multi_report_test"}}
        ]
        
        for report_data in reports_data:
            response = client.post("/api/metrics/reports", json=report_data)
            assert response.status_code == 200
        
        # Проверяем, что все отчеты созданы
        response = client.get("/api/metrics/reports")
        assert response.status_code == 200
        reports = response.json()
        assert len(reports) == 3