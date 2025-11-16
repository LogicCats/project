import pytest
from datetime import datetime
from unittest.mock import Mock, MagicMock, patch
import json

from app.services.metric_service import MetricService
from app.models.metric import MetricCreate, MetricFilter, Report

class TestMetricService:
    @pytest.fixture
    def mock_db(self):
        return Mock()

    @pytest.fixture
    def metric_service(self, mock_db):
        # Создаем моки для репозиториев
        with patch('app.services.metric_service.MetricRepo') as mock_metric_repo_class, \
             patch('app.services.metric_service.ReportRepo') as mock_report_repo_class:
            
            mock_metric_repo = Mock()
            mock_report_repo = Mock()
            
            mock_metric_repo_class.return_value = mock_metric_repo
            mock_report_repo_class.return_value = mock_report_repo
            
            service = MetricService(mock_db)
            service.metric_repo = mock_metric_repo
            service.report_repo = mock_report_repo
            
            return service

    @pytest.fixture
    def sample_metric_data(self):
        return MetricCreate(
            name="response_time",
            value=150.5,
            tags={"service": "api", "endpoint": "/users"}
        )

    @pytest.fixture
    def sample_filter(self):
        return MetricFilter(name="response_time")

    def test_create_metric_success(self, metric_service, sample_metric_data):
        """Test successful metric creation"""
        # Mock the repository response
        expected_metric = Mock()
        expected_metric.name = sample_metric_data.name
        expected_metric.value = sample_metric_data.value
        
        metric_service.metric_repo.create_metric.return_value = expected_metric

        # Call the service method
        result = metric_service.create_metric(sample_metric_data)

        # Assertions
        metric_service.metric_repo.create_metric.assert_called_once_with(sample_metric_data)
        assert result == expected_metric

    

    @patch('builtins.open')
    @patch('os.makedirs')
    def test_generate_report_success(self, mock_makedirs, mock_open, metric_service, sample_filter):
        """Test successful report generation"""
        # Mock metrics
        mock_metrics = [
            Mock(name="metric1", value=10.0, tags={"tag": "value"}, timestamp=datetime.now()),
            Mock(name="metric2", value=20.0, tags={}, timestamp=datetime.now())
        ]
        metric_service.metric_repo.get_metrics.return_value = mock_metrics
        
        # Mock file operations
        mock_file = MagicMock()
        mock_open.return_value.__enter__.return_value = mock_file
        
        # Mock report creation
        mock_report = Mock()
        mock_report.id = "report-123"
        metric_service.report_repo.create_report.return_value = mock_report

        result = metric_service.generate_report("Test Report", sample_filter, "/test/reports")

        # Assertions
        metric_service.metric_repo.get_metrics.assert_called_once_with(sample_filter)
        mock_makedirs.assert_called_once_with("/test/reports", exist_ok=True)
        mock_open.assert_called_once()
        metric_service.report_repo.create_report.assert_called_once()
        assert result == mock_report

    def test_get_reports_success(self, metric_service):
        """Test getting all reports"""
        mock_reports = [
            Mock(name="Report 1"),
            Mock(name="Report 2")
        ]
        metric_service.report_repo.get_reports.return_value = mock_reports

        result = metric_service.get_reports()

        metric_service.report_repo.get_reports.assert_called_once()
        assert len(result) == 2

    @patch('os.path.exists')
    @patch('os.remove')
    def test_delete_report_success(self, mock_remove, mock_exists, metric_service):
        """Test successful report deletion"""
        report_id = "report-123"
        mock_report = Mock()
        mock_report.file_path = "/reports/report-123.txt"
        
        metric_service.report_repo.get_report_by_id.return_value = mock_report
        mock_exists.return_value = True

        metric_service.delete_report(report_id)

        metric_service.report_repo.get_report_by_id.assert_called_once_with(report_id)
        mock_exists.assert_called_once_with("/reports/report-123.txt")
        mock_remove.assert_called_once_with("/reports/report-123.txt")
        metric_service.report_repo.delete_report.assert_called_once_with(report_id)