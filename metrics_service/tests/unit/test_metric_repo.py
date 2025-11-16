import pytest
import json
from datetime import datetime, timedelta
from unittest.mock import Mock, patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.repositories.metric_repo import MetricRepo, ReportRepo
from app.models.metric import MetricCreate, MetricFilter, Report
from app.schemas.metric_sql import MetricSQL, ReportSQL, Base

class TestMetricRepo:
    @pytest.fixture(scope="class")
    def engine(self):
        """Create test database engine"""
        engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=engine)
        return engine

    @pytest.fixture
    def db_session(self, engine):
        """Create a fresh database session for each test"""
        connection = engine.connect()
        transaction = connection.begin()
        Session = sessionmaker(autocommit=False, autoflush=False, bind=connection)
        session = Session()
        
        yield session
        
        session.close()
        transaction.rollback()
        connection.close()

    @pytest.fixture
    def metric_repo(self, db_session):
        return MetricRepo(db_session)

    @pytest.fixture
    def sample_metric_data(self):
        return MetricCreate(
            name="response_time",
            value=150.5,
            tags={"service": "api", "endpoint": "/users"}
        )

    def test_create_metric_success(self, metric_repo, sample_metric_data):
        """Test successful metric creation"""
        result = metric_repo.create_metric(sample_metric_data)
        
        assert result.name == sample_metric_data.name
        assert result.value == sample_metric_data.value
        assert result.tags == sample_metric_data.tags
        assert result.id is not None
        assert isinstance(result.timestamp, datetime)

    def test_create_metric_minimal(self, metric_repo):
        """Test metric creation with minimal data"""
        metric_data = MetricCreate(name="minimal_metric", value=42.0)
        result = metric_repo.create_metric(metric_data)
        
        assert result.name == "minimal_metric"
        assert result.value == 42.0
        assert result.tags == {}
        assert result.id is not None

    def test_get_metrics_empty(self, metric_repo):
        """Test getting metrics from empty database"""
        metrics = metric_repo.get_metrics()
        assert metrics == []

    def test_get_metrics_with_data(self, metric_repo):
        """Test getting metrics with data"""
        # Create multiple metrics
        metric1 = metric_repo.create_metric(MetricCreate(name="metric1", value=10.0, tags={"type": "test"}))
        metric2 = metric_repo.create_metric(MetricCreate(name="metric2", value=20.0, tags={"type": "test"}))
        
        metrics = metric_repo.get_metrics()
        assert len(metrics) == 2

    def test_get_metrics_with_name_filter(self, metric_repo):
        """Test getting metrics filtered by name"""
        # Create multiple metrics
        metric_repo.create_metric(MetricCreate(name="response_time", value=100.0))
        metric_repo.create_metric(MetricCreate(name="error_rate", value=0.1))
        metric_repo.create_metric(MetricCreate(name="response_time", value=200.0))
        
        filter_obj = MetricFilter(name="response_time")
        metrics = metric_repo.get_metrics(filter_obj)
        
        assert len(metrics) == 2
        assert all(metric.name == "response_time" for metric in metrics)

    def test_get_metrics_with_tags_filter(self, metric_repo):
        """Test getting metrics filtered by tags"""
        # Create multiple metrics
        metric_repo.create_metric(MetricCreate(name="metric1", value=10.0, tags={"env": "test"}))
        metric_repo.create_metric(MetricCreate(name="metric2", value=20.0, tags={"env": "prod"}))
        metric_repo.create_metric(MetricCreate(name="metric3", value=30.0, tags={"env": "test"}))
        
        filter_obj = MetricFilter(tags={"env": "test"})
        metrics = metric_repo.get_metrics(filter_obj)
        
        assert len(metrics) == 2
        assert all(metric.tags.get("env") == "test" for metric in metrics)

class TestReportRepo:
    @pytest.fixture(scope="class")
    def engine(self):
        """Create test database engine"""
        engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=engine)
        return engine

    @pytest.fixture
    def db_session(self, engine):
        """Create a fresh database session for each test"""
        connection = engine.connect()
        transaction = connection.begin()
        Session = sessionmaker(autocommit=False, autoflush=False, bind=connection)
        session = Session()
        
        yield session
        
        session.close()
        transaction.rollback()
        connection.close()

    @pytest.fixture
    def report_repo(self, db_session):
        return ReportRepo(db_session)

    @pytest.fixture
    def sample_report(self):
        filters = MetricFilter(name="test_metric")
        return Report(
            id="test-report-1",
            name="Test Report",
            filters=filters,
            file_path="/reports/test-1.txt",
            created_at=datetime.now()
        )

    def test_create_report_success(self, report_repo, sample_report):
        """Test successful report creation"""
        result = report_repo.create_report(sample_report)
        
        assert result.id == sample_report.id
        assert result.name == sample_report.name
        assert result.file_path == sample_report.file_path
        assert result.filters.name == "test_metric"

    def test_get_reports_empty(self, report_repo):
        """Test getting reports from empty database"""
        reports = report_repo.get_reports()
        assert reports == []

    def test_get_reports_with_data(self, report_repo, sample_report):
        """Test getting reports with data"""
        report_repo.create_report(sample_report)
        
        reports = report_repo.get_reports()
        assert len(reports) == 1
        assert reports[0].name == "Test Report"

    def test_get_report_by_id_success(self, report_repo, sample_report):
        """Test getting report by ID"""
        report_repo.create_report(sample_report)
        
        result = report_repo.get_report_by_id(sample_report.id)
        assert result.id == sample_report.id
        assert result.name == sample_report.name

    def test_get_report_by_id_not_found(self, report_repo):
        """Test getting non-existent report by ID"""
        with pytest.raises(KeyError):
            report_repo.get_report_by_id("non-existent-id")

    def test_delete_report_success(self, report_repo, sample_report):
        """Test successful report deletion"""
        report_repo.create_report(sample_report)
        
        # Verify report exists
        report = report_repo.get_report_by_id(sample_report.id)
        assert report is not None
        
        # Delete the report
        report_repo.delete_report(sample_report.id)
        
        # Verify report is deleted
        with pytest.raises(KeyError):
            report_repo.get_report_by_id(sample_report.id)