import time, json, os, requests

LOG_FILE = "/var/log/app/app.log"
SERVICE_NAME = os.environ.get("SERVICE_NAME", "unknown")
ENVIRONMENT = os.environ.get("ENVIRONMENT", "development")
LOG_AGGREGATOR_URL = os.environ.get("LOG_AGGREGATOR_URL", "http://log-aggregator:8080/logs")

def tail_and_forward():
    print(f"[logging-sidecar] Starting for {SERVICE_NAME}", flush=True)
    while not os.path.exists(LOG_FILE):
        print("[logging-sidecar] Waiting for log file...", flush=True)
        time.sleep(2)

    with open(LOG_FILE, "r") as f:
        f.seek(0, 2)
        while True:
            line = f.readline()
            if not line:
                time.sleep(1)
                continue
            line = line.strip()
            if not line:
                continue
            try:
                log_entry = json.loads(line)
                log_entry["service_name"] = SERVICE_NAME
                log_entry["environment"] = ENVIRONMENT
                try:
                    requests.post(LOG_AGGREGATOR_URL, json=log_entry, timeout=3)
                    print(f"[logging-sidecar] Forwarded: {log_entry}", flush=True)
                except Exception as e:
                    print(f"[logging-sidecar] Failed to forward: {e}", flush=True)
            except json.JSONDecodeError:
                print(f"[logging-sidecar] Invalid JSON: {line}", flush=True)

if __name__ == "__main__":
    tail_and_forward()
