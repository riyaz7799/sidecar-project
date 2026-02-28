# 🚀 Centralized Logging & Metrics Collection — Sidecar Pattern in Docker

A production-inspired multi-container application demonstrating the **Sidecar Pattern** for centralized observability. Three microservices each have dedicated logging and metrics sidecars running alongside them, automatically collecting and forwarding all observability data to a central aggregator — without the application knowing anything about the infrastructure.

---

## 📌 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Services & Ports](#services--ports)
- [API Endpoints](#api-endpoints)
- [Verification Guide](#verification-guide)
- [Environment Variables](#environment-variables)
- [How It Works](#how-it-works)
- [Key Design Principles](#key-design-principles)

---

## 📖 Overview

In microservices architecture, observability (logging + metrics) is a cross-cutting concern. Instead of writing logging/monitoring code inside every service, the **Sidecar Pattern** offloads this responsibility to dedicated helper containers.

This project implements:
- **3 Application Services** — each writes JSON logs to a file and exposes a `/metrics` endpoint
- **3 Logging Sidecars** — each tails the log file, enriches entries, and forwards to a central aggregator
- **3 Metrics Sidecars** — each scrapes `/metrics`, adds labels, and re-exposes enriched metrics
- **1 Log Aggregator** — receives all logs from all sidecars in one place

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Docker Network                           │
│                                                                 │
│  ┌─────────────┐    logs     ┌──────────────────┐              │
│  │ user-service│ ──────────► │ user-logging-    │              │
│  │  port:3001  │  (volume)   │ sidecar          │──────┐       │
│  │             │             └──────────────────┘      │ POST  │
│  │             │  scrape     ┌──────────────────┐      │ /logs │
│  │             │ ◄────────── │ user-metrics-    │      │       │
│  └─────────────┘             │ sidecar port:9101│      ▼       │
│                              └──────────────────┘  ┌─────────┐ │
│                                                     │  log-   │ │
│  ┌─────────────┐    logs     ┌──────────────────┐  │aggregat-│ │
│  │product-     │ ──────────► │ product-logging- │  │or       │ │
│  │service      │  (volume)   │ sidecar          │──│port:8080│ │
│  │ port:3002   │             └──────────────────┘  └─────────┘ │
│  │             │  scrape     ┌──────────────────┐      ▲       │
│  │             │ ◄────────── │ product-metrics- │      │       │
│  └─────────────┘             │ sidecar port:9102│      │       │
│                              └──────────────────┘      │       │
│                                                         │       │
│  ┌─────────────┐    logs     ┌──────────────────┐      │       │
│  │ order-      │ ──────────► │ order-logging-   │──────┘       │
│  │ service     │  (volume)   │ sidecar          │              │
│  │  port:3003  │             └──────────────────┘              │
│  │             │  scrape     ┌──────────────────┐              │
│  │             │ ◄────────── │ order-metrics-   │              │
│  └─────────────┘             │ sidecar port:9103│              │
│                              └──────────────────┘              │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
sidecar-project/
├── 📄 docker-compose.yml          # Orchestrates all 10 containers
├── 📄 .env.example                # Environment variable documentation
├── 📄 README.md                   # This file
│
├── 📂 user-service/               # User microservice (Flask, port 3001)
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── 📂 product-service/            # Product microservice (Flask, port 3002)
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── 📂 order-service/              # Order microservice (Flask, port 3003)
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── 📂 logging-sidecar/            # Tails logs, enriches, forwards to aggregator
│   ├── sidecar.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── 📂 metrics-sidecar/            # Scrapes metrics, adds labels, re-exposes
│   ├── sidecar.py
│   ├── requirements.txt
│   └── Dockerfile
│
└── 📂 log-aggregator/             # Central log receiver (Flask, port 8080)
    ├── app.py
    ├── requirements.txt
    └── Dockerfile
```

---

## ✅ Prerequisites

Make sure you have the following installed:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (v20+)
- Docker Compose v2+
- Git

Verify installation:
```bash
docker --version
docker compose version
```

---

## ⚡ Quick Start

**1. Clone the repository**
```bash
git clone https://github.com/riyaz7799/sidecar-project.git
cd sidecar-project
```

**2. Set up environment variables**
```bash
cp .env.example .env
```

**3. Build and start all containers**
```bash
docker-compose up --build
```

**4. Verify everything is running**
```bash
docker-compose ps
```

All 10 containers should show status as **healthy** within 2-3 minutes.

**5. Stop all containers**
```bash
docker-compose down
```

---

## 🌐 Services & Ports

| Service | Port | Description |
|---|---|---|
| user-service | 3001 | User microservice |
| product-service | 3002 | Product microservice |
| order-service | 3003 | Order microservice |
| log-aggregator | 8080 | Central log receiver |
| user-metrics-sidecar | 9101 | Enriched metrics for user-service |
| product-metrics-sidecar | 9102 | Enriched metrics for product-service |
| order-metrics-sidecar | 9103 | Enriched metrics for order-service |

---

## 📡 API Endpoints

### Application Services
| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check — returns `{"status": "healthy"}` |
| GET | `/` | Main endpoint — returns service name |
| GET | `/metrics` | Prometheus-format metrics |

### Log Aggregator
| Method | Endpoint | Description |
|---|---|---|
| POST | `/logs` | Receive enriched log entry — returns `202 Accepted` |
| GET | `/logs` | Retrieve last 10 received logs |
| GET | `/health` | Health check |

### Metrics Sidecars
| Method | Endpoint | Description |
|---|---|---|
| GET | `/metrics` | Enriched Prometheus metrics with labels |
| GET | `/health` | Health check |

---

## 🔍 Verification Guide

### 1. Test Health Checks
```bash
curl http://localhost:3001/health
curl http://localhost:3002/health
curl http://localhost:3003/health
```
Expected:
```json
{"status": "healthy"}
```

### 2. Trigger Log Generation
```bash
curl http://localhost:3001/
curl http://localhost:3002/
curl http://localhost:3003/
```

### 3. Verify Logs Reached Aggregator
```bash
curl http://localhost:8080/logs
```
Expected — logs contain `service_name` and `environment` added by sidecars:
```json
[
  {
    "level": "info",
    "message": "Health check called",
    "timestamp": "2026-02-28T15:31:41Z",
    "service_name": "user-service",
    "environment": "development"
  }
]
```

### 4. Verify Enriched Metrics
```bash
curl http://localhost:9101/metrics
curl http://localhost:9102/metrics
curl http://localhost:9103/metrics
```
Expected — metrics contain `service_name` and `environment` labels:
```
# HELP http_requests_total Total HTTP requests
# TYPE http_requests_total counter
http_requests_total{method="GET",path="/",service_name="user-service",environment="development"} 5
```

### 5. Check Log File Inside Container
```bash
docker exec -it mohammadriyaz-user-service-1 cat /var/log/app/app.log
```

### 6. Send a Manual Test Log to Aggregator
```bash
curl -X POST http://localhost:8080/logs \
  -H "Content-Type: application/json" \
  -d "{\"level\":\"info\",\"message\":\"test\",\"timestamp\":\"2026-02-28T00:00:00Z\",\"service_name\":\"test-service\",\"environment\":\"development\"}"
```
Expected:
```json
{"status": "accepted"}
```

---

## 🔧 Environment Variables

| Variable | Description | Default |
|---|---|---|
| `USER_SERVICE_PORT` | Port for user-service | `3001` |
| `PRODUCT_SERVICE_PORT` | Port for product-service | `3002` |
| `ORDER_SERVICE_PORT` | Port for order-service | `3003` |
| `LOG_AGGREGATOR_URL` | URL to forward logs | `http://log-aggregator:8080/logs` |
| `ENVIRONMENT` | Deployment environment label | `development` |
| `SERVICE_NAME` | Name of the service (set per container) | — |
| `APP_METRICS_URL` | Metrics URL to scrape (set per sidecar) | — |

---

## ⚙️ How It Works

### Logging Pipeline
1. App service writes a JSON log entry to `/var/log/app/app.log`
2. Logging sidecar continuously tails this file via a shared Docker volume
3. When a new line appears, sidecar parses the JSON and adds `service_name` and `environment`
4. Enriched log is sent via HTTP POST to the log aggregator
5. Log aggregator stores the last 10 logs and makes them available via GET `/logs`

### Metrics Pipeline
1. App service exposes raw Prometheus metrics at `/metrics`
2. Metrics sidecar scrapes this endpoint every 15 seconds
3. Sidecar adds `service_name` and `environment` labels to every metric line
4. Enriched metrics are served on the sidecar's own `/metrics` endpoint
5. Any Prometheus server can scrape the sidecar's endpoint for centralized collection

---

## 🎯 Key Design Principles

**Separation of Concerns** — Application services only write logs to a file and expose a local metrics endpoint. They have zero knowledge of Fluentd, Prometheus remote-write, OpenTelemetry, or any external observability tool. All forwarding and enrichment logic lives exclusively in the sidecars.

**Language Agnostic** — The sidecar pattern works regardless of what language the app is written in. All three services use Python/Flask, but they could each use a different language and the sidecars would still work identically.

**Read-Only Volume Mounts** — Logging sidecars mount the shared log volume as read-only (`:ro`), preventing accidental modification of application logs.

**Health-Driven Startup** — All sidecars wait for their corresponding application service to be healthy before starting, using Docker Compose `depends_on` with `condition: service_healthy`.

**Infrastructure Independence** — The logging and metrics infrastructure can be updated, replaced, or reconfigured without touching a single line of application code.
