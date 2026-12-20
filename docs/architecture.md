# Relay — System Architecture

## 1. Overview

Relay is an open-source, real-time webhook inspection platform designed to help developers capture, inspect, and monitor incoming HTTP requests.

The system provides temporary webhook endpoints that receive external HTTP requests, persist their contents, and distribute real-time notifications to connected clients.

Relay follows a modular backend architecture built around asynchronous request handling, persistent storage, and distributed event delivery.

The architecture is designed to support horizontal scaling, maintain clear separation of responsibilities, and provide a foundation for future development.

## 2. Architectural Principles

Relay's architecture follows these principles:

- **Separation of Concerns:** API routes, business logic, data access, and infrastructure responsibilities are separated into dedicated modules.
- **Asynchronous I/O:** FastAPI, SQLAlchemy's asynchronous interface, and Redis's asynchronous client are used to handle I/O efficiently.
- **Stateless Application Instances:** Application instances avoid relying on local in-memory state for shared application data.
- **Persistent Storage:** PostgreSQL stores users, webhook endpoints, and captured requests.
- **Distributed Event Delivery:** Redis Pub/Sub distributes events across backend instances.
- **Security by Design:** Authentication, authorization, token handling, and rate limiting are incorporated into the backend architecture.

## 3. High-Level Architecture

```text
                       External Services
                              |
                              | HTTP Webhooks
                              v
                    +----------------------+
                    |    Load Balancer     |
                    +----------------------+
                              |
                 +------------+------------+
                 |                         |
                 v                         v
          +-------------+           +-------------+
          | Backend A   |           | Backend B   |
          |   FastAPI   |           |   FastAPI   |
          +-------------+           +-------------+
                 |                         |
                 +------------+------------+
                              |
               +--------------+--------------+
               |                             |
               v                             v
         +-------------+               +-------------+
         | PostgreSQL  |               |    Redis    |
         |             |               |  Pub/Sub    |
         +-------------+               +-------------+
                                             |
                                    Event Distribution
                                             |
                                      WebSocket Clients
```

The diagram illustrates the intended multi-instance deployment model. A load balancer is a deployment component, not something required by the current local development setup.

### Component Responsibilities

| Component | Responsibility |
|---|---|
| Load Balancer | Distributes incoming traffic across backend instances in a scaled deployment. |
| FastAPI | Handles HTTP requests, authentication, webhook ingestion, and WebSocket connections. |
| PostgreSQL | Stores persistent application and webhook data. |
| Redis | Provides shared event distribution and rate-limiting infrastructure. |
| WebSocket Connections | Deliver real-time updates to connected clients. |

## 4. Backend Application Architecture

The backend is organized into modules with distinct responsibilities.

```text
backend/src/relay/
├── api/
├── core/
├── db/
├── models/
├── realtime/
├── schemas/
└── services/
```

### API Layer — `api/`

Responsible for exposing HTTP and WebSocket interfaces.

Responsibilities include:

- Defining API routes and endpoints.
- Validating incoming requests.
- Managing dependency injection.
- Applying authentication and authorization.
- Returning appropriate HTTP responses.

The API layer delegates business operations to service modules.

### Core Layer — `core/`

Contains shared application infrastructure and configuration.

Responsibilities include:

- Application settings.
- Authentication and cryptographic utilities.
- Security-related functionality.
- Rate limiting.
- Exception handling.

### Database Layer — `db/`

Responsible for database connectivity and session management.

Uses SQLAlchemy's asynchronous engine and session management to communicate with PostgreSQL.

### Models Layer — `models/`

Defines the database entities and relationships.

Core entities include:

- Users
- Webhook endpoints
- Captured webhook requests
- Authentication and token records

### Schemas Layer — `schemas/`

Contains Pydantic schemas used for request validation and response serialization.

Schemas define the data contracts exposed through the API.

### Services Layer — `services/`

Contains application business logic.

Responsibilities include:

- User registration and authentication.
- Endpoint management.
- Webhook request persistence and retrieval.
- Token lifecycle management.
- Email delivery.

Keeping business logic outside route handlers makes the application easier to maintain, test, and extend.

### Realtime Layer — `realtime/`

Handles WebSocket connections and real-time event distribution.

It manages local WebSocket connections and coordinates with Redis Pub/Sub to deliver events across backend instances.

## 5. Data Storage Architecture

Relay uses PostgreSQL as its primary persistent database.

SQLAlchemy 2.x provides the ORM layer, while Alembic manages database schema migrations.

### Core Data Relationships

```text
                 +------------------+
                 |       User       |
                 +------------------+
                          |
                          | 1:N
                          v
                 +------------------+
                 |     Endpoint     |
                 +------------------+
                          |
                          | 1:N
                          v
                 +------------------+
                 |  WebhookRequest  |
                 +------------------+
```

A user can own multiple webhook endpoints, and each endpoint can contain multiple captured requests.

Authentication-related records, including refresh tokens and email verification tokens, are associated with their respective users.

### Storage Responsibilities

**PostgreSQL**

Stores:

- User accounts and profile information.
- Webhook endpoint metadata.
- Captured request metadata and payloads.
- Refresh token hashes.
- Email verification token records.

**Redis**

Used for:

- Pub/Sub event distribution.
- Shared rate-limiting counters.

Redis is not the primary persistent store for webhook requests.

## 6. Real-Time Event Architecture

Relay uses WebSockets for delivering real-time updates and Redis Pub/Sub for distributing events across backend instances.

Each backend instance maintains its own local WebSocket connections.

When an incoming webhook is captured:

1. The backend processes the incoming HTTP request.
2. The request is persisted in PostgreSQL.
3. An event is published to Redis.
4. Backend instances subscribed to the relevant event channel receive the event.
5. Each instance forwards the event to its locally connected WebSocket clients.

This architecture allows a WebSocket client connected to one backend instance to receive updates generated by another instance.

### Why Redis Pub/Sub?

Without shared event distribution, WebSocket connections would only receive events generated within their own backend process.

Redis Pub/Sub provides a lightweight mechanism for distributing events between instances without requiring direct instance-to-instance communication.

Redis Pub/Sub provides transient message delivery rather than durable event storage. PostgreSQL remains the source of truth for captured requests.

## 7. Horizontal Scalability

Relay's backend is designed to support multiple application instances.

Each instance can independently handle HTTP requests and maintain WebSocket connections.

Shared infrastructure provides coordination:

- PostgreSQL provides shared persistent application state.
- Redis distributes real-time events between instances.
- Redis-backed rate limiting provides shared request counters.

This allows backend instances to be added behind a load balancer without depending on a single process for request storage or event distribution.

WebSocket connections remain attached to the backend instance that accepted them. Redis distributes events to the instances so that each can notify its own connected clients.

## 8. Security Architecture

Security is incorporated into multiple layers of the system.

- Passwords are hashed using Argon2.
- API access is protected using short-lived JWT access tokens.
- Refresh tokens are stored as hashes and rotated during renewal.
- WebSocket connections use short-lived, single-use authentication tickets.
- User-owned resources are protected through ownership checks.
- Authentication endpoints use Redis-backed rate limiting.
- Environment variables are used for sensitive configuration.

## 9. Design Decisions

| Decision | Reasoning |
|---|---|
| FastAPI | Asynchronous request handling and built-in API documentation. |
| PostgreSQL | Reliable relational storage and transactional consistency. |
| SQLAlchemy | Flexible ORM with asynchronous database support. |
| Redis Pub/Sub | Lightweight cross-instance event distribution. |
| WebSockets | Persistent, bidirectional real-time communication. |
| JWT Access Tokens | Stateless API authentication. |
| Refresh Token Rotation | Limits the usefulness of compromised refresh tokens. |
| Docker Compose | Consistent local infrastructure and service orchestration. |

## 10. Future Architecture Considerations

As Relay evolves, its architecture may be extended with:

- Production load balancing and deployment orchestration.
- Database connection pooling and read scaling.
- Request retention and automated cleanup.
- Improved observability and operational monitoring.
- Advanced webhook debugging capabilities.

These are future considerations rather than claims about currently implemented infrastructure.
