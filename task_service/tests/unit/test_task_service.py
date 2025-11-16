import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock, patch
from app.services.task_service import TaskService
from app.models.task import TaskCreate, TaskUpdate, TaskStatus, TaskPriority

class TestTaskService:
    @pytest.fixture
    def mock_db(self):
        return Mock()

    @pytest.fixture
    def task_service(self, mock_db):
        # Создаем мок для репозитория
        with patch('app.services.task_service.TaskRepo') as mock_repo_class:
            mock_repo = Mock()
            mock_repo_class.return_value = mock_repo
            service = TaskService(mock_db)
            service.task_repo = mock_repo  # Убедимся, что используем мок
            return service

    @pytest.fixture
    def sample_task_data(self):
        return TaskCreate(
            title="Test Task",
            description="Test Description",
            priority=TaskPriority.HIGH,
            assignee="Test User"
        )

    def test_create_task_success(self, task_service, sample_task_data):
        """Test successful task creation"""
        # Mock the repository response
        expected_task = Mock()
        expected_task.id = "test-uuid-123"
        expected_task.title = sample_task_data.title
        expected_task.status = TaskStatus.OPEN
        
        task_service.task_repo.create_task.return_value = expected_task

        # Call the service method
        result = task_service.create_task(sample_task_data)

        # Assertions
        task_service.task_repo.create_task.assert_called_once_with(sample_task_data)
        assert result == expected_task

    def test_get_tasks_success(self, task_service):
        """Test getting all tasks"""
        # Mock tasks
        mock_tasks = [
            Mock(id="1", title="Task 1"),
            Mock(id="2", title="Task 2")
        ]
        task_service.task_repo.get_tasks.return_value = mock_tasks

        result = task_service.get_tasks()

        task_service.task_repo.get_tasks.assert_called_once()
        assert len(result) == 2
        assert result[0].title == "Task 1"

    def test_assign_task_success(self, task_service):
        """Test assigning a task to a user"""
        task_id = "test-task-id"
        assignee = "New Assignee"
        
        # Mock updated task
        updated_task = Mock()
        updated_task.id = task_id
        updated_task.assignee = assignee
        
        task_service.task_repo.update_task.return_value = updated_task

        result = task_service.assign_task(task_id, assignee)

        task_service.task_repo.update_task.assert_called_once()
        # Проверяем, что вызван update_task с правильными аргументами
        call_args = task_service.task_repo.update_task.call_args
        assert call_args[0][0] == task_id  # task_id
        assert call_args[0][1].assignee == assignee  # TaskUpdate object
        assert result.assignee == assignee

    def test_change_status_success(self, task_service):
        """Test changing task status"""
        task_id = "test-task-id"
        new_status = TaskStatus.IN_PROGRESS
        
        updated_task = Mock()
        updated_task.status = new_status
        
        task_service.task_repo.update_task.return_value = updated_task

        result = task_service.change_status(task_id, new_status)

        task_service.task_repo.update_task.assert_called_once()
        call_args = task_service.task_repo.update_task.call_args
        assert call_args[0][0] == task_id  # task_id
        assert call_args[0][1].status == new_status  # TaskUpdate object
        assert result.status == new_status

    def test_get_nonexistent_task(self, task_service):
        """Test getting a task that doesn't exist"""
        task_id = "nonexistent-id"
        task_service.task_repo.get_task_by_id.side_effect = KeyError("Task not found")

        with pytest.raises(KeyError):
            task_service.get_task(task_id)

    def test_update_task_success(self, task_service):
        """Test updating a task"""
        task_id = "test-task-id"
        update_data = TaskUpdate(
            title="Updated Title",
            description="Updated Description"
        )
        
        updated_task = Mock()
        updated_task.id = task_id
        updated_task.title = "Updated Title"
        
        task_service.task_repo.update_task.return_value = updated_task

        result = task_service.update_task(task_id, update_data)

        task_service.task_repo.update_task.assert_called_once_with(task_id, update_data)
        assert result.title == "Updated Title"

    def test_delete_task_success(self, task_service):
        """Test deleting a task"""
        task_id = "test-task-id"
        
        task_service.delete_task(task_id)

        task_service.task_repo.delete_task.assert_called_once_with(task_id)