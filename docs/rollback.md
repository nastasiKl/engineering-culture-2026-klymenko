# Відкат 0.1.1 на 0.1.0

## Що сталось

Запуск `v0.1.1` без `APP_ENV` о 12:50:37:

```text
docker run --rm -p 8000:8000 ghcr.io/nastasikl/engineering-culture-2026-klymenko:v0.1.1
Стартує Трекер спільних витрат, оточення
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 661, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/fastapi/routing.py", line 265, in merged_lifespan
    async with nested_context(app) as maybe_nested_state:
               ^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.

What's next:
   Debug this container error with Gordon → docker ai "help me fix this container error"
```

## Як зрозуміли

Причину пояснює рядок `RuntimeError`: контейнеру бракує `APP_ENV`. Від першої спроби о 12:50:37 до успішної перевірки після відкату о 12:51:06 минуло 29 секунд.

## Що зробили

Запустили попередню версію:

```powershell
docker run --rm -p 8000:8000 ghcr.io/nastasikl/engineering-culture-2026-klymenko:v0.1.0
```

Перевірили сервіс о 12:51:06:

```text
curl.exe http://127.0.0.1:8000/health
{"status":"ok","version":"0.1.0"}
```

Час від невдалого запуску `v0.1.1` до здорового `/health` на `v0.1.0` — **29 секунд**.

## Що далі

`v0.1.1` запускається, якщо явно передати `APP_ENV=production`:

```powershell
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/nastasikl/engineering-culture-2026-klymenko:v0.1.1
```

Відповідь `/health` для цієї версії:

```json
{"status":"ok","version":"0.1.1"}
```

README містить перевірену команду запуску `v0.1.1` з цією змінною.

## Що зробили б інакше

Перед публікацією `v0.1.1` перевірили б саме команду запуску з README, а не лише збірку образу. У release notes одразу підкреслили б, що `APP_ENV` тепер обов’язковий.
