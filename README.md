# User Tasks API

A FastAPI-based REST API for managing users and their tasks with SQLite database.

## Features

- User management (CRUD operations)
- Task management with status tracking
- Task filtering by user and status
- Task statistics and counts
- Idempotency support for task creation
- Automatic data validation with Pydantic

## Tech Stack

- **[uv](https://github.com/astral-sh/uv)** - Fast Python package installer and resolver
- **[FastAPI](https://fastapi.tiangolo.com/)** - Modern, fast web framework for building APIs
- **[SQLAlchemy](https://www.sqlalchemy.org/)** - SQL toolkit and Object-Relational Mapping (ORM)
- **[SQLite](https://www.sqlite.org/)** - Lightweight, file-based relational database
- **[Pydantic](https://docs.pydantic.dev/)** - Data validation using Python type annotations
- **[Pytest](https://pytest.org/)** - Testing framework

## Running Locally

To run the application locally:

```bash
uv run python main.py
```

The API will be available at `http://localhost:8000`

### Interactive API Documentation

Once running, visit:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Running Tests

Run all tests:

```bash
uv run pytest tests/
```

## Database

The application uses SQLite with the database file located at `./eventual.db`.

For testing, an in-memory SQLite database is used with proper connection pooling to ensure data persistence across requests.
