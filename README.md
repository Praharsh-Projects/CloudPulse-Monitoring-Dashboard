# CloudPulse

CloudPulse is a cloud-native monitoring platform built with FastAPI, AWS Lambda compatibility (Mangum), SQLite/DynamoDB-ready data models, and a React dashboard. It tracks uptime, latency, and error rate for registered services with threshold-based alerting.

## Architecture

```mermaid
flowchart TD
  A[Service Endpoints] --> B[FastAPI Collector]
  B --> C[(Metrics Store)]
  B --> D[Alert Engine]
  C --> E[REST APIs]
  E --> F[React Dashboard]
  B --> G[AWS Lambda via Mangum]
```

## Features

- Register service endpoints for health checks
- Collect latency and status metrics on demand
- Compute and store threshold alerts
- Dashboard endpoint with per-service aggregates
- React dashboard with Chart.js visualisation
- AWS SAM template for Lambda deployment pathway

## Quick Start

```bash
cp .env.example .env
docker compose up --build
# Backend:  http://localhost:8001
# Frontend: http://localhost:5174
```

## Core API

- `POST /services` register monitored services
- `GET /services` list monitored services
- `POST /collect` collect fresh metrics and create alerts
- `GET /metrics` view metric history
- `GET /alerts` view alert history
- `GET /dashboard` view aggregated service health

## Testing

```bash
pip install -r requirements.txt
pytest
```

## AWS Deployment Path

1. Install AWS SAM CLI.
2. Run `sam build` in `infra/`.
3. Run `sam deploy --guided`.
4. Point frontend `VITE_API_BASE_URL` to API Gateway URL.

## Resume Bullets

- Designed and deployed a cloud-native service monitoring platform with FastAPI, Lambda-compatible runtime integration, metric ingestion, and threshold alerting.
- Implemented an end-to-end cloud software engineering pipeline from backend observability APIs to a React analytics dashboard.

## Milestone Mapping

- Week 1: Metric ingestion logic and local API testing
- Week 2: AWS Lambda pathway via SAM template and cloud-compatible runtime
- Week 3: React dashboard and charting
- Week 4: Alert workflow hardening, README, and deployment demo
