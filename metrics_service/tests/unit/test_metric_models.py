import pytest
from datetime import datetime
from typing import Dict, Any
from pydantic import ValidationError

from app.models.metric import Metric, MetricCreate, MetricFilter, Report

class TestMetricModels:
    def test_metric_create_valid(self):
        """Test valid metric creation"""
        metric_data = {
            "name": "response_time",
            "value": 150.5,
            "tags": {"service": "api", "endpoint": "/users"}
        }
        
        metric = MetricCreate(**metric_data)
        assert metric.name == "response_time"
        assert metric.value == 150.5
        assert metric.tags == {"service": "api", "endpoint": "/users"}

    def test_metric_create_minimal(self):
        """Test metric creation with minimal data"""
        metric = MetricCreate(name="test_metric", value=42.0)
        assert metric.name == "test_metric"
        assert metric.value == 42.0
        assert metric.tags == {}

    def test_metric_create_invalid_value(self):
        """Test metric creation with invalid value type"""
        with pytest.raises(ValidationError):
            MetricCreate(name="test", value="not_a_number")  # value should be float

    def test_metric_create_missing_required(self):
        """Test metric creation missing required fields"""
        with pytest.raises(ValidationError):
            MetricCreate()  # missing name and value

    def test_metric_filter_creation(self):
        """Test metric filter creation"""
        filter_data = {
            "name": "response_time",
            "tags": {"service": "api"},
            "start_date": datetime.now()
        }
        
        metric_filter = MetricFilter(**filter_data)
        assert metric_filter.name == "response_time"
        assert metric_filter.tags == {"service": "api"}
        assert metric_filter.start_date is not None

    def test_metric_filter_empty(self):
        """Test metric filter with no filters"""
        metric_filter = MetricFilter()
        assert metric_filter.name is None
        assert metric_filter.tags is None
        assert metric_filter.start_date is None
        assert metric_filter.end_date is None

    def test_report_creation(self):
        """Test report creation"""
        filters = MetricFilter(name="test_metric")
        created_at = datetime.now()
        
        report = Report(
            id="report-123",
            name="Test Report",
            filters=filters,
            file_path="/reports/report-123.txt",
            created_at=created_at
        )
        
        assert report.id == "report-123"
        assert report.name == "Test Report"
        assert report.filters.name == "test_metric"
        assert report.file_path == "/reports/report-123.txt"
        assert report.created_at == created_at

    def test_report_missing_required(self):
        """Test report creation missing required fields"""
        with pytest.raises(ValidationError):
            Report()  # missing all required fields

    def test_metric_full_creation(self):
        """Test full metric model creation"""
        timestamp = datetime.now()
        metric = Metric(
            id="metric-123",
            name="test_metric",
            value=100.0,
            tags={"environment": "test"},
            timestamp=timestamp
        )
        
        assert metric.id == "metric-123"
        assert metric.name == "test_metric"
        assert metric.value == 100.0
        assert metric.tags == {"environment": "test"}
        assert metric.timestamp == timestamp

    def test_metric_tags_serialization(self):
        """Test that metric tags handle complex data correctly"""
        complex_tags = {
            "service": "api",
            "endpoint": "/users",
            "version": "1.0",
            "metadata": {"count": 5, "active": True}
        }
        
        metric = MetricCreate(
            name="complex_metric",
            value=200.0,
            tags=complex_tags
        )
        
        assert metric.tags == complex_tags