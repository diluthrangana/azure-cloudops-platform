"""Synthetic hosting probe. No cloud credentials or management operations."""
import json
import logging
import os
import resource
import shutil
import ssl
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import psycopg
from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

app = FastAPI(title="AzureCloudOps hosting probe", docs_url=None, redoc_url=None)
logger = logging.getLogger("azurecloudops")
logging.basicConfig(level=logging.INFO, format="%(message)s")
started = time.monotonic()
metrics_lock = threading.Lock()
request_count = 0
request_seconds = 0.0


def identity():
    return {"profile": "local", "client": os.getenv("CLIENT_ALIAS", "client-a"),
            "instance": os.getenv("INSTANCE_ID", "unknown"), "azure_deployed": False}


def backup_observation():
    try:
        value = json.loads(Path("/run/operations/backup-status.json").read_text())
        return {"success": value["success"], "attempted_at": float(value["attempted_at"]),
                "operation": value["operation"]}
    except (OSError, ValueError, KeyError, TypeError):
        return {"success": None, "attempted_at": 0, "operation": "unavailable"}


def gateway_ready():
    url = os.getenv("GATEWAY_HEALTH_URL")
    if not url:
        return None
    try:
        context = ssl.create_default_context(cafile=os.getenv("GATEWAY_CA_FILE")) if url.startswith("https://") else None
        request = urllib.request.Request(url, headers={"Host": os.environ["GATEWAY_HEALTH_HOST"]})
        with urllib.request.urlopen(request, context=context, timeout=2) as response:
            return response.status == 200
    except (OSError, urllib.error.URLError, KeyError):
        return False


def connect():
    return psycopg.connect(host=os.getenv("DB_HOST", "db-a"), dbname="workload",
                           user="workload", connect_timeout=3,
                           password=Path(os.getenv("DB_PASSWORD_FILE", "/run/secrets/app_password")).read_text().strip(),
                           options="-c statement_timeout=3000")


def database_ready():
    try:
        with connect() as connection:
            return connection.execute("SELECT 1 FROM records LIMIT 1").description is not None
    except (psycopg.Error, OSError):
        return False


@app.middleware("http")
async def request_log(request, call_next):
    global request_count, request_seconds
    begin = time.monotonic()
    response = await call_next(request)
    elapsed = time.monotonic() - begin
    with metrics_lock:
        request_count += 1
        request_seconds += elapsed
    # Do not log query strings, headers, bodies or database errors.
    logger.info(json.dumps({"event": "http", "method": request.method,
                            "status": response.status_code,
                            "duration_ms": round((time.monotonic() - begin) * 1000, 2)}))
    return response


@app.get("/", response_class=HTMLResponse)
def dashboard():
    return Path(__file__).with_name("dashboard.html").read_text()


@app.get("/health")
def health():
    return {"status": "ok", **identity()}


@app.get("/ready")
@app.get("/api/database-health")
def ready():
    if not database_ready():
        raise HTTPException(503, "Database unavailable")
    return {"database": "ready", **identity()}


@app.get("/api/status")
def status():
    return {**identity(), "database_ready": database_ready(),
            "gateway_ready": gateway_ready(),
            "uptime_seconds": round(time.monotonic() - started),
            "host_metrics": "unavailable; host collection disabled",
            "backup_status": backup_observation(),
            "network_tests": "see dated evidence; not continuously measured",
            "latest_azure_deployment": None}


@app.get("/api/instance")
def instance():
    return identity()


class Record(BaseModel):
    key: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    value: str = Field(min_length=1, max_length=200)


@app.post("/api/records", status_code=201)
def create_record(record: Record):
    # Synthetic test data only. Public proxy denies all mutations.
    try:
        with connect() as connection:
            connection.execute("INSERT INTO records (key, value) VALUES (%s, %s)",
                               (record.key, record.value))
        return record.model_dump()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(409, "Record exists") from None
    except (psycopg.Error, OSError):
        raise HTTPException(503, "Database unavailable") from None


@app.get("/api/records")
def records():
    try:
        with connect() as connection:
            rows = connection.execute("SELECT key, value FROM records ORDER BY key LIMIT 1000").fetchall()
        return [{"key": key, "value": value} for key, value in rows]
    except (psycopg.Error, OSError):
        raise HTTPException(503, "Database unavailable") from None


@app.get("/metrics")
def metrics():
    ready_value = int(database_ready())
    observed_backup = backup_observation()
    backup_success = -1 if observed_backup["success"] is None else int(observed_backup["success"])
    observed_gateway = gateway_ready()
    gateway_value = -1 if observed_gateway is None else int(observed_gateway)
    usage = resource.getrusage(resource.RUSAGE_SELF)
    temporary = shutil.disk_usage("/tmp")
    with metrics_lock:
        count, duration = request_count, request_seconds
    return Response(f"# TYPE acops_database_ready gauge\nacops_database_ready {ready_value}\n"
                    f"# TYPE acops_gateway_ready gauge\nacops_gateway_ready {gateway_value}\n"
                    f"# TYPE acops_backup_last_attempt_success gauge\nacops_backup_last_attempt_success {backup_success}\n"
                    f"# TYPE acops_backup_last_attempt_timestamp_seconds gauge\nacops_backup_last_attempt_timestamp_seconds {observed_backup['attempted_at']}\n"
                    f"# TYPE acops_uptime_seconds gauge\nacops_uptime_seconds {time.monotonic() - started:.2f}\n"
                    f"# TYPE acops_http_requests_total counter\nacops_http_requests_total {count}\n"
                    f"# TYPE acops_http_duration_seconds_total counter\nacops_http_duration_seconds_total {duration:.6f}\n"
                    f"# TYPE acops_process_cpu_seconds_total counter\nacops_process_cpu_seconds_total {usage.ru_utime + usage.ru_stime:.6f}\n"
                    f"# TYPE acops_process_peak_rss_bytes gauge\nacops_process_peak_rss_bytes {usage.ru_maxrss * 1024}\n"
                    f"# TYPE acops_container_tmp_free_ratio gauge\nacops_container_tmp_free_ratio {temporary.free / temporary.total:.6f}\n",
                    media_type="text/plain; version=0.0.4")
