import json
import logging
import random
import time
from flask import Flask, jsonify
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("demo-app")

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "http_status"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["endpoint"],
)


def log_json(level: str, message: str, **kwargs):
    payload = {"level": level, "message": message, **kwargs}
    logger.info(json.dumps(payload))


@app.route("/health")
def health():
    REQUEST_COUNT.labels("GET", "/health", 200).inc()
    return jsonify({"status": "healthy"}), 200


@app.route("/api/orders")
def orders():
    start = time.time()
    delay = random.uniform(0.02, 0.25)
    time.sleep(delay)
    REQUEST_LATENCY.labels("/api/orders").observe(time.time() - start)
    REQUEST_COUNT.labels("GET", "/api/orders", 200).inc()
    log_json("INFO", "Orders fetched", endpoint="/api/orders", latency=round(delay, 3))
    return jsonify({"orders": [101, 102, 103]}), 200


@app.route("/error")
def trigger_error():
    REQUEST_COUNT.labels("GET", "/error", 500).inc()
    log_json("ERROR", "Simulated internal server error", endpoint="/error", status=500)
    return jsonify({"error": "Simulated failure"}), 500


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
