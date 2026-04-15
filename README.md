# User Registration API

A FastAPI-based user registration API with PostgreSQL database

## Features

- User registration with email verification
- Password hashing using Argon2
- Asynchronous database operations with asyncpg
- Asynchronous task processing with Celery
- Redis message broker
- API rate limiting
- Prometheus metrics
- Tests
- Docker containerization

## Prerequisites

- Docker
- Docker Compose

## Quick Start

### Running the Application

1. Clone the repository:
```bash
git clone <repository-url>
cd user_registration_api
```

2. Start the application with Docker Compose:
```bash
docker-compose up api celery_worker
```

The API will be available at `http://localhost:8000`

**Note**: The Celery worker is required for processing asynchronous tasks such as sending activation emails.

- API Documentation (Swagger UI): `http://localhost:8000/docs`
- API Documentation (ReDoc): `http://localhost:8000/redoc`
- Health Check: `http://localhost:8000/status`

To run in detached mode:
```bash
docker-compose up -d api celery_worker
```

To stop the application:
```bash
docker-compose down
```

### Running Tests

Run the test suite with Docker Compose:

```bash
docker-compose up tests
```

This will:
1. Start a PostgreSQL database container
2. Build and run the tests container
3. Execute all tests using pytest
4. Display the test results

To run tests with coverage:
```bash
docker-compose run --rm tests uv run pytest --cov=app --cov-report=term-missing
```

To run specific tests:
```bash
docker-compose run --rm tests uv run pytest tests/test_routes/test_router_users.py
```

## Project Structure

```
user_registration_api/
├── app/                      # Application source code
│   ├── models/              # Database models
│   ├── repositories/        # Data access layer
│   ├── routes/              # API endpoints
│   ├── services/            # Business logic
│   ├── settings/            # Configuration
│   ├── tasks/               # Celery tasks
│   ├── exceptions/          # Custom exceptions
│   └── celery_app.py        # Celery configuration
├── migrations/              # Database migrations
├── tests/                   # Test suite
│   ├── test_repositories/  # Repository tests
│   ├── test_routes/        # API endpoint tests
│   └── test_services/      # Service layer tests
├── docker-compose.yml      # Docker Compose configuration
├── Dockerfile.api          # API Docker image
└── pyproject.toml          # Project dependencies
```

## Environment Variables

Key environment variables:

### Main config
- `EXTERNAL_URL` - Exposed API URL
- `MOCK_EMAIL` - Set to True to avoid using real SMTP server

### Database
- `DB_HOST` - Database host
- `DB_PORT` - Database port
- `DB_NAME` - Database name
- `DB_USER` - Database user
- `DB_PASSWORD` - Database password
- `DB_POOL_MIN_SIZE` - Minimum connection pool size
- `DB_POOL_MAX_SIZE` - Maximum connection pool size

### Email
- `EMAIL_LOGIN` - SMTP login
- `EMAIL_PASSWORD` - SMTP password
- `EMAIL_HOST` - SMTP host
- `EMAIL_PORT` - SMTP port

### Celery
- `CELERY_BROKER_URL` - Redis broker URL (default: redis://localhost:6379/0)
- `CELERY_RESULT_BACKEND` - Redis result backend URL (default: redis://localhost:6379/0)

## Testing

The project includes comprehensive tests covering:
- Repository layer (database operations)
- Service layer (business logic)
- Route layer (API endpoints)

Tests use pytest with async support and mocking capabilities.

## Code Quality

The project uses several tools to maintain code quality:
- **ruff**: Fast Python linter and formatter
- **mypy**: Static type checking
- **pre-commit**: Git hooks for code quality checks
