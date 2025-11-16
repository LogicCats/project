from fastapi import APIRouter, Depends, HTTPException, Body
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.metric_service import MetricService
from app.models.metric import Metric, MetricCreate, MetricFilter, Report
import traceback

metric_router = APIRouter(prefix="/metrics", tags=["Metrics"])

def get_metric_service(db: Session = Depends(get_db)) -> MetricService:
    return MetricService(db)

@metric_router.get("/", response_model=list[Metric])
def get_metrics(
    name: str = None,
    start_date: str = None,
    end_date: str = None,
    metric_service: MetricService = Depends(get_metric_service)
):
    try:
        filters = MetricFilter(
            name=name,
            start_date=start_date,
            end_date=end_date
        )
        return metric_service.get_metrics(filters)
    except Exception as e:
        print(f"Error in get_metrics: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@metric_router.post("/", response_model=Metric)
def create_metric(metric: MetricCreate, metric_service: MetricService = Depends(get_metric_service)):
    try:
        print(f"Creating metric with data: {metric.model_dump()}")
        result = metric_service.create_metric(metric)
        print(f"Metric created successfully: {result.id}")
        return result
    except Exception as e:
        print(f"Error in create_metric: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@metric_router.post("/reports", response_model=Report)
def create_report(
    name: str = Body(embed=True),
    filters: MetricFilter = Body(embed=True),
    metric_service: MetricService = Depends(get_metric_service)
):
    try:
        from app.config import settings
        print(f"Creating report: {name} with filters: {filters}")
        result = metric_service.generate_report(name, filters, settings.report_storage_path)
        print(f"Report created successfully: {result.id}")
        return result
    except Exception as e:
        print(f"Error in create_report: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@metric_router.get("/reports", response_model=list[Report])
def get_reports(metric_service: MetricService = Depends(get_metric_service)):
    try:
        return metric_service.get_reports()
    except Exception as e:
        print(f"Error in get_reports: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@metric_router.get("/reports/{report_id}")
def get_report_content(report_id: str, metric_service: MetricService = Depends(get_metric_service)):
    try:
        content = metric_service.get_report_content(report_id)
        return PlainTextResponse(content)
    except KeyError:
        raise HTTPException(status_code=404, detail="Report not found")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Report file not found")
    except Exception as e:
        print(f"Error in get_report_content: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))

@metric_router.delete("/reports/{report_id}")
def delete_report(report_id: str, metric_service: MetricService = Depends(get_metric_service)):
    try:
        metric_service.delete_report(report_id)
        return {"message": "Report deleted successfully"}
    except KeyError:
        raise HTTPException(status_code=404, detail="Report not found")
    except Exception as e:
        print(f"Error in delete_report: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))