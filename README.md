\# Centralized Logging and Metrics Collection using the Sidecar Pattern



\## Overview



This project demonstrates the \*\*Sidecar Pattern\*\* in a multi-container Docker application. Three application services (user, product, order) each have a dedicated logging sidecar and metrics sidecar running alongside them. A centralized log aggregator collects all logs from the sidecars.



\## Architecture



```

user-service        --> user-logging-sidecar   --> log-aggregator

&nbsp;                   --> user-metrics-sidecar   (exposes enriched metrics on port 9101)



product-service     --> product-logging-sidecar --> log-aggregator

&nbsp;                   --> product-metrics-sidecar  (exposes enriched metrics on port 9102)



order-service       --> order-logging-sidecar  --> log-aggregator

&nbsp;                   --> order-metrics-sidecar  (exposes enriched metrics on port 9103)

```



\- \*\*App Services\*\*: Write JSON logs to a shared volume file and expose a `/metrics` endpoint.

\- \*\*Logging Sidecar\*\*: Tails the log file, enriches entries with `service\_name` and `environment`, and forwards to the log aggregator.

\- \*\*Metrics Sidecar\*\*: Scrapes the app's `/metrics` endpoint every 15 seconds, adds labels, and re-exposes enriched metrics.

\- \*\*Log Aggregator\*\*: Receives all logs via HTTP POST and stores the last 10 in memory.



\## Prerequisites



\- \[Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running

\- Docker Compose v2+



\## Setup and Running



\### 1. Clone the repository



```bash

git clone <your-repo-url>

cd sidecar-project

```



\### 2. Configure environment variables



```bash

copy .env.example .env

```



\### 3. Build and start all services



```bash

docker-compose up --build

```



Wait about 1-2 minutes for all containers to become healthy.



\### 4. Stop all services



```bash

docker-compose down

```



\## Service Ports



| Service | Port |

|---|---|

| user-service | 3001 |

| product-service | 3002 |

| order-service | 3003 |

| log-aggregator | 8080 |

| user-metrics-sidecar | 9101 |

| product-metrics-sidecar | 9102 |

| order-metrics-sidecar | 9103 |



\## Verification



\### Health Checks

```bash

curl http://localhost:3001/health

curl http://localhost:3002/health

curl http://localhost:3003/health

```



\### Trigger Logs

```bash

curl http://localhost:3001/

curl http://localhost:3002/

curl http://localhost:3003/

```



\### View Aggregated Logs (with enriched fields)

```bash

curl http://localhost:8080/logs

```



Expected response includes `service\_name` and `environment` fields added by the logging sidecar:

```json

\[

&nbsp; {

&nbsp;   "level": "info",

&nbsp;   "message": "Health check called",

&nbsp;   "timestamp": "2026-02-28T15:31:41Z",

&nbsp;   "service\_name": "user-service",

&nbsp;   "environment": "development"

&nbsp; }

]

```



\### View Enriched Metrics

```bash

curl http://localhost:9101/metrics

curl http://localhost:9102/metrics

curl http://localhost:9103/metrics

```



Expected response includes `service\_name` and `environment` labels added by the metrics sidecar:

```

\# HELP http\_requests\_total Total HTTP requests

\# TYPE http\_requests\_total counter

http\_requests\_total{method="GET",path="/",service\_name="user-service",environment="development"} 5

```



\### Check Logs Inside a Container

```bash

docker exec -it mohammadriyaz-user-service-1 cat /var/log/app/app.log

```



\## Environment Variables



| Variable | Description | Default |

|---|---|---|

| USER\_SERVICE\_PORT | Port for user service | 3001 |

| PRODUCT\_SERVICE\_PORT | Port for product service | 3002 |

| ORDER\_SERVICE\_PORT | Port for order service | 3003 |

| LOG\_AGGREGATOR\_URL | URL of the log aggregator | http://log-aggregator:8080/logs |

| ENVIRONMENT | Deployment environment label | development |

| SERVICE\_NAME | Name of the service (set per container) | - |

| APP\_METRICS\_URL | URL of the app metrics endpoint (set per sidecar) | - |



\## Project Structure



```

sidecar-project/

├── docker-compose.yml          # Orchestrates all services and sidecars

├── .env.example                # Environment variable documentation

├── README.md                   # This file

├── user-service/

│   ├── app.py                  # Flask app with /health and /metrics endpoints

│   ├── requirements.txt

│   └── Dockerfile

├── product-service/

│   ├── app.py

│   ├── requirements.txt

│   └── Dockerfile

├── order-service/

│   ├── app.py

│   ├── requirements.txt

│   └── Dockerfile

├── logging-sidecar/

│   ├── sidecar.py              # Tails log file, enriches, and forwards logs

│   ├── requirements.txt

│   └── Dockerfile

├── metrics-sidecar/

│   ├── sidecar.py              # Scrapes and re-exposes enriched metrics

│   ├── requirements.txt

│   └── Dockerfile

└── log-aggregator/

&nbsp;   ├── app.py                  # Receives and stores logs via HTTP

&nbsp;   ├── requirements.txt

&nbsp;   └── Dockerfile

```



\## Key Design Decisions



\*\*Separation of Concerns\*\*: Application services only write logs to a file and expose a local metrics endpoint. They have zero knowledge of Fluentd, Prometheus remote-write, or any external observability tool. All forwarding and enrichment logic lives in the sidecars.



\*\*Shared Volume for Logs\*\*: Each app and its logging sidecar share a named Docker volume mounted at `/var/log/app`. The sidecar mounts it as read-only (`:ro`) for security.



\*\*Network Communication\*\*: Sidecars communicate with their app service using Docker's internal DNS (service names as hostnames). The metrics sidecar scrapes `http://user-service:3001/metrics` over the Docker network.



\*\*Label Enrichment\*\*: Both sidecars add `service\_name` and `environment` fields/labels via environment variables, making logs and metrics identifiable in a centralized system.

