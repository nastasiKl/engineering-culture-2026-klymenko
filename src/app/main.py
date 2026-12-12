"""HTTP-шар сервісу: ендпойнти спільних витрат."""

from typing import Any

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus
from app.storage import storage

app = FastAPI(title=settings.app_name, version=__version__)

print(f"Стартує {settings.app_name}, оточення {settings.app_env}")


@app.exception_handler(RequestValidationError)
async def handle_validation_error(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    errors = []
    for error in exc.errors():
        location = [
            str(part)
            for part in error["loc"]
            if part not in {"body", "query", "path", "header", "cookie"}
        ]
        errors.append(
            {
                "field": ".".join(location) or "request",
                "message": _validation_message(error),
            }
        )
    return JSONResponse(status_code=422, content={"errors": errors})


def _validation_message(error: dict[str, Any]) -> str:
    error_type = error.get("type")
    context = error.get("ctx", {})

    if error_type == "missing":
        return "Поле є обов’язковим."
    if error_type == "string_too_short":
        minimum = context.get("min_length", 1)
        return f"Довжина значення має бути не меншою за {minimum}."
    if error_type == "string_too_long":
        maximum = context.get("max_length", 200)
        return f"Значення не може бути довшим за {maximum} символів."
    if error_type == "enum":
        choices = ", ".join(status.value for status in ItemStatus)
        return f"Значення має бути одним із: {choices}."
    if error_type == "string_type":
        return "Значення має бути текстом."
    if error_type in {"model_type", "model_attributes_type"}:
        return "Тіло запиту має бути JSON-об’єктом."
    return "Значення має некоректний формат."


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None, sort: str = "created_at"
) -> list[Item]:
    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]

    newest_first = sort.startswith("-")
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")
    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)

@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    print(f"Створено запис {item.id}")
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
