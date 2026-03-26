from datetime import datetime

from pydantic import BaseModel, Field


class ServiceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=128)
    url: str = Field(min_length=6, max_length=512)
    latency_threshold_ms: float = Field(default=200.0, gt=1)
    error_rate_threshold: float = Field(default=0.1, ge=0.0, le=1.0)


class ServiceOut(BaseModel):
    id: int
    name: str
    url: str
    latency_threshold_ms: float
    error_rate_threshold: float


class MetricOut(BaseModel):
    service_id: int
    status_code: int
    latency_ms: float
    is_error: int
    timestamp: datetime


class AlertOut(BaseModel):
    service_id: int
    message: str
    trigger_value: float
    timestamp: datetime


class DashboardItem(BaseModel):
    service_id: int
    service_name: str
    latest_status_code: int
    average_latency_ms: float
    error_rate: float
    checks: int


class DashboardResponse(BaseModel):
    items: list[DashboardItem]
