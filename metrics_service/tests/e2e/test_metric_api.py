import pytest
import requests
import time
from datetime import datetime

BASE_URL = "http://localhost:8001/api"

class TestMetricAPI:
    def setup_method(self):
        """Wait for service to be ready"""
        time.sleep(2)

    def test_service_health(self):
        """Test that service is running"""
        response = requests.get("http://localhost:8001/")
        print(f"Health check status: {response.status_code}")
        print(f"Health check response: {response.text}")
        assert response.status_code == 200

    def test_get_metrics_empty(self):
        """Test getting empty metrics list"""
        response = requests.get(f"{BASE_URL}/metrics")
        print(f"GET /metrics status: {response.status_code}")
        print(f"GET /metrics response: {response.text}")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_create_metric_success(self):
        """Test successful metric creation"""
        metric_data = {
            "name": "e2e_test_metric",
            "value": 99.9,
            "tags": {
                "environment": "test",
                "service": "e2e_test"
            }
        }
        
        print(f"Sending POST to {BASE_URL}/metrics with data: {metric_data}")
        response = requests.post(f"{BASE_URL}/metrics", json=metric_data)
        print(f"POST /metrics status: {response.status_code}")
        print(f"POST /metrics response: {response.text}")
        
        if response.status_code == 500:
            try:
                error_detail = response.json()
                print(f"Error JSON: {error_detail}")
            except:
                print(f"Error text: {response.text}")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}. Response: {response.text}"
        
        metric = response.json()
        assert metric["name"] == metric_data["name"]
        assert metric["value"] == metric_data["value"]
        assert metric["tags"] == metric_data["tags"]
        assert "id" in metric
        assert "timestamp" in metric
        
        return metric["id"]

    def test_get_metrics_with_filters(self):
        """Test getting metrics with query parameters"""
        # First create a metric
        metric_id = self.test_create_metric_success()
        
        response = requests.get(f"{BASE_URL}/metrics?name=e2e_test_metric")
        print(f"GET /metrics with filter status: {response.status_code}")
        print(f"GET /metrics with filter response: {response.text}")
        
        assert response.status_code == 200
        
        metrics = response.json()
        assert len(metrics) >= 1
        assert any(metric["name"] == "e2e_test_metric" for metric in metrics)

    def test_create_report(self):
        """Test creating a report"""
        # First create some metrics
        self.test_create_metric_success()
        
        report_data = {
            "name": "E2E Test Report",
            "filters": {
                "name": "e2e_test_metric",
                "tags": {"environment": "test"}
            }
        }
        
        print(f"Sending POST to {BASE_URL}/metrics/reports with data: {report_data}")
        response = requests.post(f"{BASE_URL}/metrics/reports", json=report_data)
        print(f"POST /metrics/reports status: {response.status_code}")
        print(f"POST /metrics/reports response: {response.text}")
        
        if response.status_code == 500:
            try:
                error_detail = response.json()
                print(f"Error JSON: {error_detail}")
            except:
                print(f"Error text: {response.text}")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}. Response: {response.text}"
        
        report = response.json()
        assert report["name"] == report_data["name"]
        assert "id" in report
        assert "file_path" in report
        assert "created_at" in report
        
        return report["id"]

    def test_get_reports(self):
        """Test getting all reports"""
        # First create a report
        report_id = self.test_create_report()
        
        response = requests.get(f"{BASE_URL}/metrics/reports")
        print(f"GET /metrics/reports status: {response.status_code}")
        print(f"GET /metrics/reports response: {response.text}")
        
        assert response.status_code == 200
        
        reports = response.json()
        assert len(reports) >= 1
        assert any(report["name"] == "E2E Test Report" for report in reports)

    def test_get_report_content(self):
        """Test getting report content"""
        # First create a report
        report_id = self.test_create_report()
        
        response = requests.get(f"{BASE_URL}/metrics/reports/{report_id}")
        print(f"GET /metrics/reports/{{report_id}} status: {response.status_code}")
        print(f"GET /metrics/reports/{{report_id}} response preview: {response.text[:200]}...")
        
        assert response.status_code == 200
        
        content = response.text
        assert "E2E Test Report" in content
        assert "e2e_test_metric" in content

    def test_delete_report(self):
        """Test deleting a report"""
        # First create a report
        report_id = self.test_create_report()
        
        # Delete the report
        response = requests.delete(f"{BASE_URL}/metrics/reports/{report_id}")
        print(f"DELETE /metrics/reports/{{report_id}} status: {response.status_code}")
        print(f"DELETE /metrics/reports/{{report_id}} response: {response.text}")
        
        assert response.status_code == 200
        assert response.json()["message"] == "Report deleted successfully"

    def test_create_metric_minimal(self):
        """Test creating metric with minimal data"""
        metric_data = {
            "name": "minimal_metric",
            "value": 42.0
        }
        
        response = requests.post(f"{BASE_URL}/metrics", json=metric_data)
        print(f"POST /metrics (minimal) status: {response.status_code}")
        print(f"POST /metrics (minimal) response: {response.text}")
        
        if response.status_code == 500:
            try:
                error_detail = response.json()
                print(f"Error JSON: {error_detail}")
            except:
                print(f"Error text: {response.text}")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}. Response: {response.text}"
        
        metric = response.json()
        assert metric["name"] == "minimal_metric"
        assert metric["value"] == 42.0
        assert metric["tags"] == {}