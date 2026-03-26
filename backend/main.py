from fastapi import Depends, FastAPI, HTTPException
from mangum import Mangum
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .db_models import Alert, Metric, Service
from .models import AlertOut, DashboardResponse, MetricOut, ServiceCreate, ServiceOut
from .monitor import collect_metrics, dashboard_summary

app = FastAPI(title="CloudPulse", version="1.0.0")


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/services", response_model=ServiceOut)
def create_service(payload: ServiceCreate, db: Session = Depends(get_db)) -> ServiceOut:
    existing = db.execute(select(Service).where(Service.name == payload.name)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="Service name already exists")

    service = Service(
        name=payload.name,
        url=payload.url,
        latency_threshold_ms=payload.latency_threshold_ms,
        error_rate_threshold=payload.error_rate_threshold,
    )
    db.add(service)
    db.commit()
    db.refresh(service)
    return ServiceOut(
        id=service.id,
        name=service.name,
        url=service.url,
        latency_threshold_ms=service.latency_threshold_ms,
        error_rate_threshold=service.error_rate_threshold,
    )


@app.get("/services", response_model=list[ServiceOut])
def list_services(db: Session = Depends(get_db)) -> list[ServiceOut]:
    rows = db.execute(select(Service).order_by(Service.id.asc())).scalars().all()
    return [
        ServiceOut(
            id=row.id,
            name=row.name,
            url=row.url,
            latency_threshold_ms=row.latency_threshold_ms,
            error_rate_threshold=row.error_rate_threshold,
        )
        for row in rows
    ]


@app.post("/collect")
def collect(db: Session = Depends(get_db)) -> dict[str, int]:
    return collect_metrics(db)


@app.get("/metrics", response_model=list[MetricOut])
def metrics(service_id: int | None = None, db: Session = Depends(get_db)) -> list[MetricOut]:
    query = select(Metric).order_by(desc(Metric.created_at)).limit(200)
    if service_id is not None:
        query = query.where(Metric.service_id == service_id)

    rows = db.execute(query).scalars().all()
    return [
        MetricOut(
            service_id=row.service_id,
            status_code=row.status_code,
            latency_ms=row.latency_ms,
            is_error=row.is_error,
            timestamp=row.created_at,
        )
        for row in rows
    ]


@app.get("/alerts", response_model=list[AlertOut])
def alerts(db: Session = Depends(get_db)) -> list[AlertOut]:
    rows = db.execute(select(Alert).order_by(desc(Alert.created_at)).limit(200)).scalars().all()
    return [
        AlertOut(
            service_id=row.service_id,
            message=row.message,
            trigger_value=row.trigger_value,
            timestamp=row.created_at,
        )
        for row in rows
    ]


@app.get("/dashboard", response_model=DashboardResponse)
def dashboard(db: Session = Depends(get_db)) -> DashboardResponse:
    return DashboardResponse(items=dashboard_summary(db))


handler = Mangum(app)
