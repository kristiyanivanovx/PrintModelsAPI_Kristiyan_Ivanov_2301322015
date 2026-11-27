# Print Models Catalog API

REST API for a catalog of 3D-printable models. The project uses FastAPI, SQLAlchemy 2, Pydantic 2, SQLite, and Alembic.

## Setup

Python 3.10 or later is required.

```powershell
cd src
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set the final two digits of your faculty number in `.env` as `FACULTY_NUMBER`. The maximum copy count for `/scaled` is `50 + those two digits`. Then apply the migrations and start the API:

```powershell
alembic upgrade head
uvicorn app.main:app --reload
```

Swagger UI: <http://127.0.0.1:8000/docs>. The `print_models.db` database is created by the first migration and is excluded from Git. On startup, the application checks for migration `0002_difficulty` and instructs you to run `alembic upgrade head` if the database is missing or outdated.

## API

All resources are available under `/api/v1`.

| Resource | Routes |
| --- | --- |
| Designers | `GET/POST /designers`, `GET/PATCH/DELETE /designers/{id}`, `GET /designers/{id}/models` |
| Categories | `GET/POST /categories`, `GET/PATCH/DELETE /categories/{id}` |
| Materials | `GET/POST /materials`, `GET/PATCH/DELETE /materials/{id}` |
| Print models | `GET/POST /models`, `GET/PATCH/DELETE /models/{id}`, `GET /models/{id}/scaled?copies=...` |
| Model materials | `GET /models/{id}/materials`, `POST/PATCH/DELETE /models/{id}/materials/{material_id}` |

`GET /models` accepts `name`, `category_id`, `max_print_time`, `skip`, and `limit`. Provided filters are combined with AND in the SQL query. `GET /models/{id}/materials` returns every material with its quantity and unit. `/scaled` calculates proportional quantities only in the response and does not modify the database.

Adding the same material twice, duplicating a category or material name, or duplicating a model name for the same designer returns 409. A material in use and a designer with models cannot be deleted (409). Deleting a model removes its material links, while deleting a category leaves its models uncategorized. Unique names are compared case-insensitively and incoming names are trimmed.

## Migrations

- `0001_initial`: creates tables for designers, categories, materials, models, and associations.
- `0002_difficulty`: adds the required difficulty level (`easy`, `medium`, `hard`) and migrates existing records with `medium`.

Modify the database schema through new Alembic migrations. The application does not call `Base.metadata.create_all()`.