# Runbook

## Як запустити

Локально з кореня репозиторію:

```bash
cp .env.example .env
APP_ENV=local make run
```

Опублікований контейнер запускайте з явним середовищем:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/nastasikl/engineering-culture-2026-klymenko:v0.1.1
```

## Як перевірити, що сервіс живий

```bash
curl --fail http://127.0.0.1:8000/health
```

Очікується HTTP 200 і JSON з `status` рівним `ok`. Для API документації відкрийте `http://127.0.0.1:8000/docs`.

## Де логи

Uvicorn пише стартові повідомлення та HTTP-запити в stdout/stderr. Для контейнера дивіться вивід процесу у терміналі; якщо контейнер запущено у фоні, виконайте:

```bash
docker logs <container-id>
```

Рівень журналювання задається змінною `APP_LOG_LEVEL`.

## Як відкотити реліз

Якщо новий контейнер не стартує або health check не проходить, зупиніть його `Ctrl+C` і запустіть попередній перевірений тег. Для інциденту з `v0.1.1` команда відкату до `v0.1.0` така:

```bash
docker run --rm -p 8000:8000 ghcr.io/nastasikl/engineering-culture-2026-klymenko:v0.1.0
```

Докладний журнал тренування з командами й результатами: [docs/rollback.md](rollback.md).
