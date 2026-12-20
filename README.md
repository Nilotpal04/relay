# Relay

**Capture. Inspect. Monitor.**

Relay is an open-source, real-time webhook inspection platform built for developers.

It provides temporary webhook endpoints that allow developers to capture, inspect, and monitor incoming HTTP requests in real time.

Whether you're integrating services like Stripe, GitHub, or Discord, debugging your own webhook integrations, or developing event-driven applications, Relay gives you a centralized environment to understand exactly what your applications receive.

## Features

### Webhook Management

- **Temporary Webhook Endpoints** — Create dedicated endpoints to receive incoming HTTP requests.
- **Endpoint Ownership** — Manage endpoints securely with user-based authorization.
- **Request Capture** — Automatically capture incoming webhook requests and their metadata.

### Request Inspection

- **Detailed Request Inspection** — Inspect HTTP methods, headers, query parameters, payloads, content types, source IPs, and timestamps.
- **Request History** — Persist and retrieve previously captured requests.
- **Search and Filtering** — Search captured requests and filter them by HTTP method.
- **Pagination** — Efficiently browse large collections of captured requests.
- **Request Management** — Retrieve and delete individual requests or clear an endpoint's request history.

### Real-time Communication

- **WebSocket Updates** — Receive incoming webhook events in real time without repeatedly polling the API.
- **Redis Pub/Sub** — Distribute webhook events across multiple backend instances.
- **Multi-instance Event Delivery** — Maintain real-time event delivery when the backend is horizontally scaled.

### Authentication and Security

- **User Authentication** — Register and authenticate using email or username.
- **JWT Authentication** — Secure API access using short-lived access tokens.
- **Refresh Token Rotation** — Rotate refresh tokens to maintain sessions securely.
- **Email Verification** — Deliver email verification links during registration.
- **Secure Password Storage** — Hash passwords using Argon2.
- **Rate Limiting** — Protect authentication endpoints using Redis-backed rate limiting.
- **WebSocket Authentication** — Authenticate WebSocket connections using short-lived, single-use tickets.

## Architecture

Relay follows a modular backend architecture designed with separation of concerns, asynchronous I/O, and horizontal scalability in mind.

### Technology Stack

| Component               | Technology             |
| ----------------------- | ---------------------- |
| Backend                 | Python, FastAPI        |
| Database                | PostgreSQL             |
| ORM                     | SQLAlchemy 2.x         |
| Database Migrations     | Alembic                |
| Authentication          | JWT, Argon2            |
| Real-time Communication | WebSockets             |
| Event Distribution      | Redis Pub/Sub          |
| Rate Limiting           | Redis                  |
| Email Delivery          | aiosmtplib             |
| Testing                 | pytest, HTTPX          |
| Package Management      | uv                     |
| Infrastructure          | Docker, Docker Compose |

**Planned frontend:** React, TypeScript, Vite, and Tailwind CSS.

### High-level Architecture

```text
                    External Services
                           |
                           | HTTP Webhooks
                           v
                  +-------------------+
                  |   Relay Backend   |
                  |      FastAPI      |
                  +-------------------+
                     |       |      |
                     |       |      |
                     v       v      v
                PostgreSQL  Redis  Mailpit / SMTP
                     |       |
                     |       | Pub/Sub
                     |       v
                     |  Backend Instances
                     |       |
                     v       v
                Request   WebSocket
                Storage   Connections
                              |
                              v
                       Future Dashboard
```

The backend handles incoming webhook requests, persists their data in PostgreSQL, and publishes real-time events through Redis Pub/Sub. Connected WebSocket clients receive these events through their respective backend instances.

## Project Structure

```text
relay/
├── backend/
│   ├── src/
│   │   └── relay/
│   │       ├── api/
│   │       ├── core/
│   │       ├── db/
│   │       ├── models/
│   │       ├── realtime/
│   │       ├── schemas/
│   │       └── services/
│   ├── migrationts/
│   ├── tests/
│   ├── Dockerfile
│   ├── alembic.ini
│   └── pyproject.toml
├── infra/
│   └── compose.yaml
├── docs/
└── README.md
```

## Getting Started

### Prerequisites

Make sure you have the following installed:

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)
- [Docker](https://docs.docker.com/get-docker/)
- Docker Compose
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/Nilotpal04/relay.git
cd relay
```

### 2. Configure Environment Variables

Create the root `.env` file and configure the required application, database, Redis, authentication, and email settings.

Keep environment files and secrets out of version control.

### 3. Start Infrastructure

From the repository root:

```bash
docker compose --env-file .env -f infra/compose.yaml up -d
```

This starts the supporting infrastructure, including PostgreSQL, Redis, and Mailpit.

### 4. Install Backend Dependencies

```bash
cd backend
uv sync
```

### 5. Run Database Migrations

```bash
uv run alembic upgrade head
```

### 6. Start the Development Server

```bash
uv run uvicorn relay.main:app --reload
```

The backend API will be available at:

- **API:** [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **Swagger UI:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

Mailpit's local web interface is available at:

- **Mailpit:** [http://127.0.0.1:8025](http://127.0.0.1:8025)

## Running Tests

Relay uses pytest for automated testing.

From the `backend/` directory:

```bash
uv run pytest -v
```

Tests use a dedicated PostgreSQL test database configured through `TEST_DATABASE_URL`.

Make sure the test database is separate from your development database before running the test suite.

## Development Status

Relay is currently under active development.

The backend foundation is being developed first, with the frontend dashboard planned as the next major development phase.

### Implemented

- [x] Webhook endpoint creation and management.
- [x] HTTP request capture and PostgreSQL persistence.
- [x] Request retrieval and deletion.
- [x] Request search, filtering, and pagination.
- [x] User registration and authentication.
- [x] JWT access tokens and refresh token rotation.
- [x] Email verification token generation and email delivery.
- [x] User profile management.
- [x] Endpoint ownership and authorization.
- [x] WebSocket-based real-time updates.
- [x] Redis Pub/Sub integration.
- [x] Multi-instance event delivery.
- [x] Redis-backed authentication rate limiting.
- [x] Global exception handling.
- [x] Docker-based backend infrastructure.
- [x] Initial automated security and authentication tests.

### Roadmap

- [ ] Expand automated backend test coverage.
- [ ] Improve API documentation and developer guides.
- [ ] Add request retention and automated cleanup.
- [ ] Build the frontend dashboard and request inspector.
- [ ] Improve observability, logging, and operational monitoring.
- [ ] Add advanced webhook debugging capabilities.

## Security

Security is an important consideration in Relay's design.

- Passwords are stored using Argon2 hashing.
- Access tokens are short-lived.
- Refresh tokens are stored as hashes and rotated during renewal.
- WebSocket connections use short-lived, single-use authentication tickets.
- Authentication endpoints are protected by Redis-backed rate limiting.
- User-owned endpoints and captured requests are protected by ownership checks.
- Secrets and credentials must never be committed to the repository.

For security vulnerabilities, please report them responsibly rather than publicly disclosing exploitable details.

## Contributing

Relay is being developed as an open-source project.

Contributions, suggestions, bug reports, and discussions are welcome.

If you'd like to contribute:

1. Fork the repository.
2. Create a feature branch.
3. Make your changes and add relevant tests.
4. Open a pull request with a clear description of your changes.

## License

License information will be added before the first public release.
