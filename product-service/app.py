from flask import Flask, jsonify
import json, os, datetime

app = Flask(__name__)
LOG_FILE = "/var/log/app/app.log"
request_count = 0

def write_log(level, message):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    log_entry = {
        "level": level,
        "message": message,
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z"
    }
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(log_entry) + "\n")

@app.route("/health")
def health():
    write_log("info", "Health check called")
    return jsonify({"status": "healthy"}), 200

@app.route("/")
def home():
    global request_count
    request_count += 1
    write_log("info", "Home endpoint called on product-service")
    return jsonify({"service": "product-service"}), 200

@app.route("/metrics")
def metrics():
    global request_count
    body = (
        "# HELP http_requests_total Total HTTP requests\n"
        "# TYPE http_requests_total counter\n"
        f'http_requests_total{{method="GET",path="/"}} {request_count}\n'
    )
    return body, 200, {"Content-Type": "text/plain"}

if __name__ == "__main__":
    write_log("info", "product-service starting")
    app.run(host="0.0.0.0", port=3002)
