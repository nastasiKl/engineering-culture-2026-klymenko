"""HTTP routes and in-memory request observability for the service."""

from __future__ import annotations

import json
import logging
import threading
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus
from app.storage import storage
from app.summary import router as summary_router


class JsonFormatter(logging.Formatter):
    """Format application events as one JSON object per log line."""

    def format(self, record: logging.LogRecord) -> str:
        fields = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname.lower(),
        }
        fields.update(getattr(record, "structured_fields", {}))
        return json.dumps(fields, ensure_ascii=False)


logger = logging.getLogger("app.events")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
logger.propagate = False

_metrics_lock = threading.Lock()
_status_codes: dict[str, int] = {}
_durations_ms: list[float] = []
_requests_total = 0
_errors_total = 0


def _log_event(level: int, **fields: object) -> None:
    logger.log(level, str(fields.get("event", "application")), extra={"structured_fields": fields})


def _record_request(status: int, duration_ms: float) -> None:
    global _requests_total, _errors_total
    with _metrics_lock:
        _requests_total += 1
        if status >= 500:
            _errors_total += 1
        key = str(status)
        _status_codes[key] = _status_codes.get(key, 0) + 1
        _durations_ms.append(duration_ms)


def _metrics_snapshot() -> dict[str, object]:
    with _metrics_lock:
        ordered = sorted(_durations_ms)
        if ordered:
            p95_index = min(len(ordered) - 1, round(0.95 * (len(ordered) - 1)))
            p95 = round(ordered[p95_index], 3)
        else:
            p95 = 0.0
        return {
            "requests_total": _requests_total,
            "errors_total": _errors_total,
            "status_codes": dict(_status_codes),
            "duration_ms_p95": p95,
        }


@asynccontextmanager
async def _lifespan(app: FastAPI):
    async with settings.lifespan(app):
        _log_event(
            logging.INFO,
            event="service.start",
            request_id=uuid.uuid4().hex,
            app_env=settings.app_env,
        )
        yield


app = FastAPI(title=settings.app_name, version=__version__, lifespan=_lifespan)
app.include_router(summary_router)


@app.middleware("http")
async def log_request(request: Request, call_next) -> Response:
    request_id = uuid.uuid4().hex
    request.state.request_id = request_id
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        duration_ms = (time.perf_counter() - started) * 1000
        _record_request(500, duration_ms)
        _log_event(
            logging.ERROR,
            event="request",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status=500,
            duration_ms=round(duration_ms, 3),
            error_class=type(exc).__name__,
        )
        raise

    duration_ms = (time.perf_counter() - started) * 1000
    status = response.status_code
    _record_request(status, duration_ms)
    level = logging.ERROR if status >= 500 else logging.WARNING if status >= 400 else logging.INFO
    _log_event(
        level,
        event="request",
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        status=status,
        duration_ms=round(duration_ms, 3),
    )
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(Exception)
async def unhandled_exception_response(request: Request, exc: Exception) -> JSONResponse:
    """Preserve the request ID on the generic 500 response from Starlette."""
    request_id = getattr(request.state, "request_id", uuid.uuid4().hex)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"},
        headers={"X-Request-ID": request_id},
    )


@app.get("/health")
def health() -> dict[str, str]:
    """Simple liveness probe for the pipeline and monitoring."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def metrics() -> dict[str, object]:
    """Return process-local request counters and the observed p95 latency."""
    return _metrics_snapshot()


@app.get("/items", response_model=list[Item])
def list_items(status: ItemStatus | None = None, sort: str = "created_at") -> list[Item]:
    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]

    newest_first = sort.startswith("-")
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")
    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate, request: Request) -> Item:
    item = storage.add(payload)
    _log_event(
        logging.INFO,
        event="item.created",
        request_id=request.state.request_id,
        item_id=item.id,
    )
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> Response:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return Response(status_code=204)
