from flask import Flask, request, jsonify

app = Flask(__name__)
logs = []

@app.route("/logs", methods=["POST"])
def receive_log():
    data = request.get_json()
    if data:
        logs.append(data)
        if len(logs) > 10:
            logs.pop(0)
        print(f"[log-aggregator] Received: {data}", flush=True)
        return jsonify({"status": "accepted"}), 202
    return jsonify({"error": "invalid"}), 400

@app.route("/logs", methods=["GET"])
def get_logs():
    return jsonify(logs), 200

@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
