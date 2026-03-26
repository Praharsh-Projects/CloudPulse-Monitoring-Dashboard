import os
import time

import httpx
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from .db_models import Alert, Metric, Service


def check_service(service: Service) -> tuple[int, float, int, str | None]:
    timeout_seconds = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "5"))
    start = time.perf_counter()

    try:
        response = httpx.get(service.url, timeout=timeout_seconds)
        latency = (time.perf_counter() - start) * 1000
        is_error = 1 if response.status_code >= 400 else 0
        return response.status_code, latency, is_error, None
    except Exception as exc:
        latency = (time.perf_counter() - start) * 1000
        return 0, latency, 1, str(exc)


def _recent_error_rate(db: Session, service_id: int, window: int) -> float:
    query = (
        select(Metric)
        .where(Metric.service_id == service_id)
        .order_by(desc(Metric.created_at))
        .limit(window)
    )
    rows = db.execute(query).scalars().all()
    if not rows:
        return 0.0
    errors = sum(metric.is_error for metric in rows)
    return errors / len(rows)


def collect_metrics(db: Session, service_ids: list[int] | None = None) -> dict[str, int]:
    service_query = select(Service)
    if service_ids:
        service_query = service_query.where(Service.id.in_(service_ids))

    services = db.execute(service_query).scalars().all()
    window = int(os.getenv("COLLECTION_WINDOW", "20"))

    metrics_written = 0
    alerts_created = 0

    for service in services:
        status_code, latency_ms, is_error, error_text = check_service(service)

        metric = Metric(
            service_id=service.id,
            status_code=status_code,
            latency_ms=latency_ms,
            is_error=is_error,
        )
        db.add(metric)
        db.flush()
        metrics_written += 1

        if latency_ms > service.latency_threshold_ms:
            db.add(
                Alert(
                    service_id=service.id,
                    message=f"Latency threshold exceeded for {service.name}",
                    trigger_value=latency_ms,
                )
            )
            alerts_created += 1

        error_rate = _recent_error_rate(db, service.id, window)
        if error_rate > service.error_rate_threshold:
            db.add(
                Alert(
                    service_id=service.id,
                    message=f"Error rate threshold exceeded for {service.name}",
                    trigger_value=error_rate,
                )
            )
            alerts_created += 1

        if error_text:
            db.add(
                Alert(
                    service_id=service.id,
                    message=f"Request failed for {service.name}: {error_text[:220]}",
                    trigger_value=1.0,
                )
            )
            alerts_created += 1

    db.commit()
    return {"services_checked": len(services), "metrics_written": metrics_written, "alerts_created": alerts_created}


def dashboard_summary(db: Session) -> list[dict]:
    services = db.execute(select(Service)).scalars().all()
    items = []

    for service in services:
        latest_metric = db.execute(
            select(Metric)
            .where(Metric.service_id == service.id)
            .order_by(desc(Metric.created_at))
            .limit(1)
        ).scalar_one_or_none()

        aggregate = db.execute(
            select(
                func.count(Metric.id),
                func.avg(Metric.latency_ms),
                func.avg(Metric.is_error),
            ).where(Metric.service_id == service.id)
        ).one()

        checks = int(aggregate[0] or 0)
        avg_latency = float(aggregate[1] or 0.0)
        error_rate = float(aggregate[2] or 0.0)

        items.append(
            {
                "service_id": service.id,
                "service_name": service.name,
                "latest_status_code": latest_metric.status_code if latest_metric else 0,
                "average_latency_ms": round(avg_latency, 2),
                "error_rate": round(error_rate, 3),
                "checks": checks,
            }
        )

    return items
