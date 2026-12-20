# Clinic API

Полноценный REST API для предметной области **«Клиника»** (вариант 8) на **FastAPI**.

Реализованы все ключевые концепции курса:

- слоистая архитектура `Routes → Services → Repositories → DB`;
- связи между таблицами через foreign key;
- Pydantic-модели и валидация;
- JWT-аутентификация + bcrypt;
- кастомные исключения и единый формат ошибок;
- логирование через middleware с `request_id`;
- интеграция с внешним API (лекарства) через паттерн **Adapter**;
- S3-хранилище (MinIO) для загрузки файлов (результаты анализов в PDF);
- **асинхронный стек** (`async/await` во всех слоях);
- **Docker Compose** для полного стека (PostgreSQL + MinIO + API);
- Dockerfile, `.env.example`, Swagger UI на `/docs`.

---

## Сущности и связи

| Сущность       | Описание                                  |
|----------------|-------------------------------------------|
| `User`         | аккаунт для аутентификации (email/пароль/роль) |
| `Doctor`       | врач (специализация, контакты)            |
| `Patient`      | пациент (контакты, дата рождения)         |
| `Appointment`  | приём/запись к врачу                      |
| `MedicalRecord`| история болезни пациента                  |
| `Document`     | загруженный файл (результат анализа) в S3 |

Связи:

- `Appointment → Doctor` (many-to-one)
- `Appointment → Patient` (many-to-one)
- `MedicalRecord → Patient` (many-to-one)
- `MedicalRecord → Doctor` (many-to-one, опционально)
- `Document → Patient` (many-to-one), `Document → MedicalRecord` (many-to-one, опционально)

---

## Бизнес-логика

1. **Запись на приём с проверкой расписания врача** — нельзя создать приём,
   пересекающийся по времени с уже существующим активным приёмом того же врача.
2. **История болезней пациента** — `GET /patients/{id}/medical-records`.
3. **Информация о лекарствах** — поиск через внешний API RxNav (NIH) через Adapter.
4. **Загрузка результатов анализов (PDF) в S3** — `POST /patients/{id}/documents`.

---

## Технологии

- Python 3.12, FastAPI, uvicorn
- SQLAlchemy 2.x (**async**, `asyncpg` / `aiosqlite`), PostgreSQL
- Pydantic v2, pydantic-settings
- bcrypt, PyJWT
- boto3 (S3 / MinIO, через threadpool)
- httpx (async-клиент для внешнего API)

---

## Запуск

### 1. Локально

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # отредактируйте значения при необходимости
uvicorn app.main:app --reload
```

Для быстрого локального запуска без PostgreSQL можно временно указать SQLite
в `.env`: `DATABASE_URL=sqlite+aiosqlite:///./clinic.db`.

### 2. Docker Compose (полный стек: PostgreSQL + MinIO + API)

```bash
docker compose up --build
```

Поднимает:

- `db` — PostgreSQL 16 (порт `5432`);
- `minio` — S3-совместимое хранилище (API `9000`, консоль `9001`);
- `minio-init` — создаёт бакет `clinic-documents`;
- `api` — FastAPI-приложение (порт `8000`).

Приложение ждёт готовности БД и создания бакета, затем создаёт таблицы и стартует.

### 3. Только приложение в Docker

```bash
docker build -t clinic-api .
docker run --rm -p 8000:8000 --env-file .env clinic-api
```

> Приложение само создаёт таблицы при старте (`Base.metadata.create_all`).

### 4. Swagger UI

Откройте `http://localhost:8000/docs`.

---

## Переменные окружения

См. [.env.example](./.env.example). Основные:

| Переменная                        | Назначение                          |
|-----------------------------------|-------------------------------------|
| `DATABASE_URL`                    | строка подключения к БД             |
| `JWT_SECRET_KEY`                  | секрет для подписи JWT              |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | время жизни access-токена          |
| `CORS_ORIGINS`                    | список разрешённых origin (JSON)   |
| `S3_ENDPOINT_URL` / `S3_BUCKET` … | настройки S3 / MinIO               |
| `MEDICATION_API_BASE_URL`         | базовый URL API лекарств           |

---

## Примеры API

### Регистрация и вход

```bash
# регистрация
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"doctor@clinic.com","password":"secret123","role":"doctor"}'

# вход → получаем access_token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"doctor@clinic.com","password":"secret123"}'
```

### Защищённые эндпоинты (требуют `Authorization: Bearer <token>`)

```bash
TOKEN="<access_token>"

# создать врача
curl -X POST http://localhost:8000/api/v1/doctors \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"first_name":"Ivan","last_name":"Petrov","specialization":"Therapist","email":"ivan@clinic.com"}'

# создать пациента
curl -X POST http://localhost:8000/api/v1/patients \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"first_name":"Anna","last_name":"Sidorova","email":"anna@mail.com","birth_date":"1990-05-12"}'

# записать на приём (проверка пересечений расписания врача)
curl -X POST http://localhost:8000/api/v1/appointments \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"doctor_id":1,"patient_id":1,"start_time":"2026-12-21T10:00:00","end_time":"2026-12-21T11:00:00","reason":"Checkup"}'

# история болезни пациента
curl -X POST http://localhost:8000/api/v1/medical-records \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"patient_id":1,"doctor_id":1,"diagnosis":"Flu","treatment":"Rest and fluids"}'

curl http://localhost:8000/api/v1/patients/1/medical-records \
  -H "Authorization: Bearer $TOKEN"

# поиск лекарств через внешний API
curl 'http://localhost:8000/api/v1/medications/search?query=aspirin' \
  -H "Authorization: Bearer $TOKEN"

# загрузка результата анализа (PDF) в S3
curl -X POST http://localhost:8000/api/v1/patients/1/documents \
  -H "Authorization: Bearer $TOKEN" \
  -F 'file=@result.pdf;type=application/pdf'
```

### Формат ошибок (единый)

```json
{
  "error": {
    "code": "appointment_time_conflict",
    "message": "The doctor already has an appointment overlapping this time slot",
    "request_id": "…",
    "details": null
  }
}
```

---

## Структура проекта

```
app/
├── main.py                 # создание приложения, CORS, middleware, роутеры
├── config.py               # настройки (pydantic-settings)
├── database.py             # engine, сессия, Base, get_db, init_db
├── models/                 # SQLAlchemy-модели
├── schemas/                # Pydantic-модели (in/out)
├── repositories/           # инкапсуляция SQL
├── services/               # бизнес-логика
├── core/                   # security, exceptions, error_handlers, logging
├── integrations/           # адаптеры: RxNav, S3/MinIO
└── api/
    ├── deps.py             # get_current_user (Depends)
    └── routes/             # эндпоинты
```
