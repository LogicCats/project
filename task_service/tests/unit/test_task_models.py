import pytest
from datetime import datetime
from pydantic import ValidationError

from app.models.task import Task, TaskCreate, TaskUpdate, TaskStatus, TaskPriority

class TestTaskModels:
    def test_task_create_valid(self):
        """Test valid task creation"""
        task_data = {
            "title": "Test Task",
            "description": "Test Description",
            "priority": TaskPriority.MEDIUM,
            "assignee": "Test User"
        }
        
        task = TaskCreate(**task_data)
        assert task.title == "Test Task"
        assert task.status == TaskStatus.OPEN

    def test_task_create_invalid_priority(self):
        """Test task creation with invalid priority"""
        with pytest.raises(ValidationError):
            TaskCreate(
                title="Test Task",
                priority="invalid_priority"  # Invalid value
            )

    def test_task_update_partial(self):
        """Test partial task update"""
        update_data = {"title": "Updated Title"}
        task_update = TaskUpdate(**update_data)
        
        assert task_update.title == "Updated Title"
        assert task_update.description is None

    def test_task_status_enum(self):
        """Test task status enum values"""
        assert TaskStatus.OPEN.value == "OPEN"
        assert TaskStatus.IN_PROGRESS.value == "IN_PROGRESS"
        assert TaskStatus.COMPLETED.value == "COMPLETED"