[![CI](https://github.com/nastasiKl/engineering-culture-2026-klymenko/actions/workflows/ci.yml/badge.svg)](https://github.com/nastasiKl/engineering-culture-2026-klymenko/actions/workflows/ci.yml)

# Трекер спільних витрат

## Призначення

Трекер спільних витрат — HTTP-сервіс для друзів, сусідів і сімей, які разом оплачують покупки. Він дає змогу додавати витрати та переглядати спільний список записів. Для кожного запису можна задати суму, опис і статус. Дані зберігаються в пам’яті процесу та очищаються після перезапуску сервісу.

## Вимоги

- Python 3.12 або новіший
- GNU Make 4.x
- Git 2.x
- `curl` для перевірки `/health`
- Docker Engine або Docker Desktop для запуску опублікованого образу
- На Windows запускайте команди в Ubuntu WSL2; Makefile використовує Unix-шлях `.venv/bin/python`

## Запуск

У Linux, macOS або Ubuntu WSL2:

```bash
git clone https://github.com/nastasiKl/engineering-culture-2026-klymenko.git
cd engineering-culture-2026-klymenko
cp .env.example .env
APP_ENV=local make run
```

`make run` створює `.venv`, встановлює залежності й запускає сервіс. Перевірте його в іншому терміналі:

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.0"}
```

Інтерактивна документація API доступна за адресою `http://127.0.0.1:8000/docs`.

Запуск опублікованого образу `v0.1.1`:

```powershell
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/nastasikl/engineering-culture-2026-klymenko:v0.1.1
```

## Конфігурація

`make run` читає змінні з `.env`. Скопіюйте `.env.example` у `.env`; для локального запуску `APP_ENV=local` передається командою вище. `.env` не додавайте до Git.

| Змінна | Призначення | Значення за замовчуванням |
| --- | --- | --- |
| `APP_NAME` | Назва сервісу в документації API | `Трекер спільних витрат` |
| `APP_ENV` | Назва середовища; потрібна для старту сервісу | Немає, змінна обов’язкова |
| `APP_HOST` | Адреса, на якій слухає сервер | `127.0.0.1` |
| `APP_PORT` | Порт HTTP-сервера | `8000` |
| `APP_LOG_LEVEL` | Рівень журналювання | `info` |
| `APP_RELOAD` | Автоматично перезапускати сервер після змін коду | `0`; `make run` вмикає `1` |
| `INTERNAL_API_KEY` | Ключ для доступу до `GET /summary`; без ключа endpoint повертає `503` | Немає; заповніть для використання `/summary` |

## Тести

```bash
make test
```

Успішний прогін завершується підсумком `33 passed`.

## Документація

- [Документація проєкту в репозиторії](docs/index.md)
- [Сайт документації на GitHub Pages](https://nastasikl.github.io/engineering-culture-2026-klymenko/)
