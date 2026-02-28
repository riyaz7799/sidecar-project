import time, os, threading, requests
from flask import Flask, Response

app = Flask(__name__)
SERVICE_NAME = os.environ.get("SERVICE_NAME", "unknown")
ENVIRONMENT = os.environ.get("ENVIRONMENT", "development")
APP_METRICS_URL = os.environ.get("APP_METRICS_URL", "http://user-service:3001/metrics")

enriched_metrics = "# no metrics yet\n"

def enrich_metrics(raw):
    lines = raw.splitlines()
    result = []
    for line in lines:
        if line.startswith("#") or not line.strip():
            result.append(line)
        else:
            if "{" in line:
                line = line.replace("}", f',service_name="{SERVICE_NAME}",environment="{ENVIRONMENT}"}}', 1)
            else:
                parts = line.rsplit(" ", 1)
                if len(parts) == 2:
                    line = f'{parts[0]}{{service_name="{SERVICE_NAME}",environment="{ENVIRONMENT}"}} {parts[1]}'
            result.append(line)
    return "\n".join(result)

def scrape_loop():
    global enriched_metrics
    while True:
        try:
            resp = requests.get(APP_METRICS_URL, timeout=5)
            if resp.status_code == 200:
                enriched_metrics = enrich_metrics(resp.text)
                print(f"[metrics-sidecar] Scraped metrics for {SERVICE_NAME}", flush=True)
        except Exception as e:
            print(f"[metrics-sidecar] Scrape failed: {e}", flush=True)
        time.sleep(15)

@app.route("/metrics")
def metrics():
    return Response(enriched_metrics, content_type="text/plain")

@app.route("/health")
def health():
    return {"status": "healthy"}, 200

if __name__ == "__main__":
    t = threading.Thread(target=scrape_loop, daemon=True)
    t.start()
    app.run(host="0.0.0.0", port=9100)
