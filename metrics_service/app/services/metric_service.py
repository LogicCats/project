import os
import json
from datetime import datetime
from typing import List  # Добавляем импорт
from sqlalchemy.orm import Session
from app.models.metric import Metric, MetricCreate, MetricFilter, Report
from app.repositories.metric_repo import MetricRepo, ReportRepo

class MetricService:
    def __init__(self, db: Session):
        self.metric_repo = MetricRepo(db)
        self.report_repo = ReportRepo(db)
    
    def get_metrics(self, filters: MetricFilter) -> List[Metric]:  # Заменяем list[Metric] на List[Metric]
        return self.metric_repo.get_metrics(filters)
    
    def create_metric(self, metric: MetricCreate) -> Metric:
        return self.metric_repo.create_metric(metric)
    
    def generate_report(self, name: str, filters: MetricFilter, storage_path: str) -> Report:
        import uuid
        
        metrics_data = self.get_metrics(filters)
        
        # Создание отчета
        report_id = str(uuid.uuid4())
        
        # Создаем директорию, если не существует
        os.makedirs(storage_path, exist_ok=True)
        file_path = os.path.join(storage_path, f"{report_id}.txt")
        
        # Запись отчета в файл
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(f"Report: {name}\n")
            f.write(f"Generated at: {datetime.now()}\n")
            f.write(f"Filters: {json.dumps(filters.model_dump(), default=str)}\n\n")
            f.write("Metrics:\n")
            for metric in metrics_data:
                f.write(f"- {metric.name}: {metric.value} (tags: {metric.tags}) at {metric.timestamp}\n")
        
        report = Report(
            id=report_id,
            name=name,
            filters=filters,
            file_path=file_path,
            created_at=datetime.now()
        )
        
        return self.report_repo.create_report(report)
    
    def get_reports(self) -> List[Report]:  # Заменяем list[Report] на List[Report]
        return self.report_repo.get_reports()
    
    def get_report_content(self, report_id: str) -> str:
        report = self.report_repo.get_report_by_id(report_id)
        with open(report.file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def delete_report(self, report_id: str) -> None:
        report = self.report_repo.get_report_by_id(report_id)
        if os.path.exists(report.file_path):
            os.remove(report.file_path)
        self.report_repo.delete_report(report_id)