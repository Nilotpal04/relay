# Webhook Request Lifecycle

This document explains how Relay handles an incoming webhook, stores it, and delivers real-time updates to connected clients.

## 1. Receiving a Webhook

Every endpoint created in Relay has a unique URL that external services can send HTTP requests to.

When a webhook arrives, the backend identifies the endpoint using its token and captures the incoming request.

Relay collects information such as:

- HTTP method
- Request headers
- Query parameters
- Request body
- Content type
- Source IP
- Received timestamp

Webhook capture endpoints are publicly accessible so external services can send requests without needing a Relay user session.

## 2. Persisting the Request

Once the request is received, Relay creates a webhook request record and stores it in PostgreSQL.

Each captured request is associated with the endpoint it belongs to.

The original request body is stored as binary data, allowing Relay to preserve the received payload rather than treating every payload as JSON.

## 3. Publishing Real-Time Events

After a request is successfully persisted, Relay publishes an event through Redis Pub/Sub.

The event contains the information needed by connected clients to identify and retrieve the newly captured request.

Redis allows the event to reach backend instances other than the one that received the original webhook.

## 4. Delivering WebSocket Updates

Each backend instance maintains its own WebSocket connections.

When an instance receives an event from Redis, it forwards that event to the relevant connected clients.

This means a client can receive webhook updates even when the incoming request was handled by another backend instance.

## 5. Viewing Request History

Real-time notifications are useful, but they are not the source of truth.

Captured requests remain stored in PostgreSQL and can be retrieved through the API.

Relay also supports:

- Searching captured requests.
- Filtering by HTTP method.
- Paginating request history.
- Retrieving individual requests.
- Deleting individual requests or clearing an endpoint's history.

## Request Flow

```text
External Service
       |
       | HTTP Request
       v
Relay API
       |
       v
Identify Endpoint
       |
       v
Capture Request
       |
       v
PostgreSQL
       |
       v
Redis Pub/Sub
       |
       v
Backend Instances
       |
       v
WebSocket Clients
       |
       v
Real-time Update
```

## Important Notes

- Webhook capture does not require user authentication. The endpoint token identifies the destination.
- Access to endpoint management and captured request history is protected by user ownership checks.
- PostgreSQL stores the captured requests; Redis is used for event distribution.
- Redis Pub/Sub does not guarantee message persistence. Clients can retrieve missed requests from PostgreSQL using the API.
