FROM python:3.12-slim

LABEL org.opencontainers.image.source="https://github.com/nastasiKl/engineering-culture-2026-klymenko"

WORKDIR /app

# Ставимо зафіксовані залежності окремим шаром, щоб зміни коду не скидали кеш.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Конфігурація надходить через оточення; файл .env в образ не копіюємо.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

COPY src/ ./src/

# Запускаємо сервіс від окремого непривілейованого користувача.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Публікуємо порт сервісу та запускаємо модуль застосунку.
EXPOSE 8000
CMD ["python", "-m", "app"]
