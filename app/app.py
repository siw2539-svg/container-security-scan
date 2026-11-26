"""Small Flask web app with a Redis-backed visit counter.

Two containers: this app + Redis. Used to practise Docker, Kubernetes and image scanning.
"""

import os
import socket

import redis
from flask import Flask, jsonify

app = Flask(__name__)
cache = redis.Redis(
    host=os.environ.get("REDIS_HOST", "redis"),
    port=int(os.environ.get("REDIS_PORT", "6379")),
    socket_connect_timeout=2,
)


@app.get("/")
def index():
    visits = cache.incr("visits")
    return jsonify(message="Hello from the container security lab", visits=visits, pod=socket.gethostname())


@app.get("/healthz")
def healthz():
    """Liveness: the process is up."""
    return jsonify(status="ok")


@app.get("/readyz")
def readyz():
    """Readiness: only take traffic when Redis is reachable."""
    try:
        cache.ping()
    except redis.exceptions.RedisError:
        return jsonify(status="redis unavailable"), 503
    return jsonify(status="ready")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
