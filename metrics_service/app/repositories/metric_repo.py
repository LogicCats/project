import json
from datetime import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.schemas.metric_sql import MetricSQL, ReportSQL
from app.models.metric import Metric, MetricCreate, MetricFilter, Report

class MetricRepo:
    def __init__(self, db: Session):
        self.db = db
    
    def get_metrics(self, filters: Optional[MetricFilter] = None) -> List[Metric]:
        try:
            query = self.db.query(MetricSQL)
            
            if filters:
                if filters.name:
                    query = query.filter(MetricSQL.name == filters.name)
                if filters.start_date:
                    query = query.filter(MetricSQL.timestamp >= filters.start_date)
                if filters.end_date:
                    query = query.filter(MetricSQL.timestamp <= filters.end_date)
            
            db_metrics = query.all()
            metrics = []
            
            for db_metric in db_metrics:
                # Безопасное преобразование tags
                tags = {}
                if db_metric.tags:
                    try:
                        tags = json.loads(db_metric.tags)
                    except json.JSONDecodeError:
                        tags = {}
                
                metric = Metric(
                    id=str(db_metric.id),
                    name=db_metric.name,
                    value=db_metric.value,
                    tags=tags,
                    timestamp=db_metric.timestamp
                )
                metrics.append(metric)
            
            # Дополнительная фильтрация по tags в памяти
            if filters and filters.tags:
                filtered_metrics = []
                for metric in metrics:
                    match = True
                    for key, value in filters.tags.items():
                        if metric.tags.get(key) != value:
                            match = False
                            break
                    if match:
                        filtered_metrics.append(metric)
                return filtered_metrics
            
            return metrics
        except Exception as e:
            print(f"Error in get_metrics: {e}")
            return []
    
    def create_metric(self, metric: MetricCreate) -> Metric:
        try:
            # Безопасная сериализация tags
            tags_json = "{}"
            if metric.tags:
                try:
                    # Сериализуем с обработкой datetime
                    def default_serializer(obj):
                        if isinstance(obj, datetime):
                            return obj.isoformat()
                        raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
                    
                    tags_json = json.dumps(metric.tags, default=default_serializer)
                except Exception as e:
                    print(f"Error serializing tags: {e}")
                    tags_json = "{}"
            
            db_metric = MetricSQL(
                name=metric.name,
                value=metric.value,
                tags=tags_json,
                timestamp=datetime.now()
            )
            self.db.add(db_metric)
            self.db.commit()
            self.db.refresh(db_metric)
            
            # Возвращаем метрику с правильными tags
            return Metric(
                id=str(db_metric.id),
                name=db_metric.name,
                value=db_metric.value,
                tags=metric.tags,  # Используем оригинальные tags
                timestamp=db_metric.timestamp
            )
        except Exception as e:
            self.db.rollback()
            print(f"Error creating metric: {e}")
            raise

class ReportRepo:
    def __init__(self, db: Session):
        self.db = db
    
    def get_reports(self) -> List[Report]:
        try:
            db_reports = self.db.query(ReportSQL).all()
            reports = []
            
            for db_report in db_reports:
                # Безопасное преобразование filters
                filters_data = {}
                if db_report.filters:
                    try:
                        filters_data = json.loads(db_report.filters)
                    except json.JSONDecodeError:
                        filters_data = {}
                
                filters = MetricFilter(**filters_data)
                
                report = Report(
                    id=str(db_report.id),
                    name=db_report.name,
                    filters=filters,
                    file_path=db_report.file_path,
                    created_at=db_report.created_at
                )
                reports.append(report)
            
            return reports
        except Exception as e:
            print(f"Error in get_reports: {e}")
            return []
    
    def get_report_by_id(self, id: str) -> Report:
        db_report = self.db.query(ReportSQL).filter(ReportSQL.id == id).first()
        if not db_report:
            raise KeyError(f"Report with id={id} not found")
        
        # Безопасное преобразование filters
        filters_data = {}
        if db_report.filters:
            try:
                filters_data = json.loads(db_report.filters)
            except json.JSONDecodeError:
                filters_data = {}
        
        filters = MetricFilter(**filters_data)
        
        return Report(
            id=str(db_report.id),
            name=db_report.name,
            filters=filters,
            file_path=db_report.file_path,
            created_at=db_report.created_at
        )
    
    def create_report(self, report: Report) -> Report:
        try:
            # Безопасная сериализация filters
            filters_json = "{}"
            if report.filters:
                try:
                    # Сериализуем с обработкой datetime
                    def default_serializer(obj):
                        if isinstance(obj, datetime):
                            return obj.isoformat()
                        raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
                    
                    filters_dict = report.filters.model_dump()
                    filters_json = json.dumps(filters_dict, default=default_serializer)
                except Exception as e:
                    print(f"Error serializing filters: {e}")
                    filters_json = "{}"
            
            db_report = ReportSQL(
                id=report.id,
                name=report.name,
                filters=filters_json,
                file_path=report.file_path,
                created_at=report.created_at
            )
            self.db.add(db_report)
            self.db.commit()
            self.db.refresh(db_report)
            return report
        except Exception as e:
            self.db.rollback()
            print(f"Error creating report: {e}")
            raise
    
    def delete_report(self, id: str) -> None:
        db_report = self.db.query(ReportSQL).filter(ReportSQL.id == id).first()
        if not db_report:
            raise KeyError(f"Report with id={id} not found")
        
        self.db.delete(db_report)
        self.db.commit()