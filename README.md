# Book Catalog FastAPI Service

A lightweight FastAPI application that exposes CRUD operations for a `Book` resource backed by SQLite and SQLAlchemy. It includes pagination, filtering, simple transaction handling, and both unit/integration tests.

## Requirements

- Python 3.11+
- pip

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## Database & Migrations

SQLite is used for simplicity and lives in `app.db` by default. Database schema changes are managed through Alembic migrations, so run the migrations before starting the API:

```bash
alembic upgrade head
```

To start from a clean slate locally, delete `app.db` and rerun the command above. The Alembic configuration respects the `DATABASE_URL` environment variable, so you can point it at PostgreSQL (or another SQLAlchemy-supported database) without changing code.

To create a new migration after editing SQLAlchemy models:

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

## Running the app

Set an API key (skip this step to use the dev default, but always override it in real deployments):

```bash
export API_KEY="local-dev-key"
```

```bash
uvicorn app.main:app --reload
```

Visit `http://127.0.0.1:8000/docs` for the interactive Swagger UI.

All requests to `/items` endpoints must include the header `X-API-Key: <your key>`. The default development key is `local-dev-key`.

### Run with Docker

Build the container image and start the server (the entrypoint runs Alembic migrations before launching Uvicorn):

```bash
docker build -t book-catalog-api .
docker run --rm -p 8000:8000 book-catalog-api
```

Or use the provided Compose file, which mounts the SQLite database file so data persists across restarts:

```bash
docker compose up --build
```

Override `DATABASE_URL` (e.g., to point at PostgreSQL) and `API_KEY` via `docker run -e DATABASE_URL=... -e API_KEY=...` or by editing the Compose file.

### Authentication

- Header: `X-API-Key`
- Default key: `local-dev-key` (set the `API_KEY` environment variable to change it)
- Protected endpoints: all `/items` routes require the header; `/health` remains public for probes.
- Swagger UI: open `/docs`, click **Authorize**, enter `local-dev-key` (or your configured value) in the `X-API-Key` field, then hit **Authorize** to have the header automatically added to subsequent requests.

## API Overview

| Method | Path          | Description                              |
| ------ | ------------- | ---------------------------------------- |
| POST   | `/items/`     | Create a new book                        |
| GET    | `/items/`     | List books with optional filters/paging  |
| GET    | `/items/{id}` | Retrieve a single book                   |
| PUT    | `/items/{id}` | Update a book                            |
| DELETE | `/items/{id}` | Soft-delete (deactivate) a book          |

List endpoint supports `skip`, `limit`, `author`, and `search` query parameters.

## Testing

```bash
pytest
```

The suite includes:
- Unit tests for pure business logic (`generate_catalog_code`).
- Integration tests hitting the FastAPI endpoints via `httpx`.

## Notes

- Creation is wrapped in a transaction that inserts the row, flushes the generated ID, and updates a human-friendly catalog code in a single commit.
- Deletion is implemented as a soft delete by marking `is_active = False`, so records remain available for audits/restores.
- A custom aggregate SQL query is used to compute list totals and author counts.
- Collection GET endpoints return items sorted by newest first (descending `created_at`).
- Extend the project with authentication, Dockerization, or other integrations as needed.
