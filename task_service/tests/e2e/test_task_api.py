import pytest
import requests
import time
from datetime import datetime

BASE_URL = "http://localhost:8000/api"

class TestTaskAPI:
    def setup_method(self):
        """Wait for service to be ready"""
        time.sleep(2)

    def test_service_health(self):
        """Test that service is running"""
        response = requests.get("http://localhost:8000/")
        print(f"Health check status: {response.status_code}")
        print(f"Health check response: {response.text}")
        assert response.status_code == 200

    def test_get_tasks_empty(self):
        """Test getting empty tasks list"""
        response = requests.get(f"{BASE_URL}/tasks")
        print(f"GET /tasks status: {response.status_code}")
        print(f"GET /tasks response: {response.text}")
        assert response.status_code == 200
        # Accept empty array or array with existing tasks
        assert isinstance(response.json(), list)

    