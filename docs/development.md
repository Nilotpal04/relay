# Development Guide

This guide covers setting up Relay locally and running the backend during development.

## Prerequisites

Make sure you have these installed:

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)
- Docker and Docker Compose
- Git

## 1. Clone the Repository

```bash
git clone https://github.com/Nilotpal04/relay.git
cd relay
```

## 2. Configure Environment Variables

Create a `.env` file in the project root.

Configure the required database, Redis, authentication, and SMTP settings.

For automated tests, also configure `TEST_DATABASE_URL` to point to a separate PostgreSQL test database.

Never commit your `.env` file or expose credentials.

## 3. Start Infrastructure

From the repository root, run:

```bash
docker compose --env-file .env -f infra/compose.yaml up -d
```

This starts the supporting services:

- PostgreSQL
- Redis
- Mailpit

Mailpit provides a local inbox for testing email delivery.

## 4. Install Dependencies

Move into the backend directory:

```bash
cd backend
uv sync
```

## 5. Run Database Migrations

Apply the database migrations:

```bash
uv run alembic upgrade head
```

## 6. Start the Backend

Run the development server:

```bash
uv run uvicorn relay.main:app --reload
```

The API will be available at:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

Mailpit's web interface is available at http://127.0.0.1:8025.

## 7. Running Tests

From the `backend/` directory:

```bash
uv run pytest -v
```

Tests use a separate PostgreSQL database configured through `TEST_DATABASE_URL`.

Make sure the test database is running and that the environment variable is loaded before running the tests.

## 8. Working on Changes

A simple workflow for contributing to Relay:

1. Understand the existing implementation before changing it.
2. Keep changes focused and organized.
3. Add or update tests when necessary.
4. Run the test suite before committing.
5. Write clear commit messages.
6. Push your changes to your branch.

For API exploration and manual testing, use Swagger UI or an API client such as Bruno.

---

Happy building!
