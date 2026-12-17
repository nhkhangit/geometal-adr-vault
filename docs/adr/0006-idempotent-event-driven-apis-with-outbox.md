# ADR-0006: Idempotent Event-Driven OpenAPI & Transactional Outbox

- **Status:** Accepted
- **Date:** 2026-12-17
- **Author:** Khang Nguyen (Technical Lead -> Solution Architect)
- **Domain:** Event-Driven Architecture & Distributed Reliability

## Context

Partner-facing OpenAPI write endpoints experience transient network retries and timeout replays. Calling downstream Kafka brokers directly inside an HTTP handler risks dual-write inconsistency: either the database commits while Kafka publishing fails, or an event emits for a rolled-back transaction.

```mermaid
sequenceDiagram
    participant C as Partner Client
    participant API as OpenAPI Gateway
    participant DB as Relational DB + Outbox
    participant K as Kafka Broker
    C->>API: POST /api/v1/transfers (Idempotency-Key)
    API->>DB: Verify Key + Write Domain State + Outbox Row (1 ACID Tx)
    API-->>C: 202 Accepted (Safe Replay on Retry)
    DB->>K: Async OutboxPublisher Relay
```

## Decision

Enforce `Idempotency-Key` SHA-256 payload hashing on mutating partner endpoints and persist domain state alongside an outbox event row inside a single ACID transaction, relayed asynchronously to Kafka (`event-driven-openapi-blueprint`).

## Consequences

- **Positive:** Eliminates dual-write anomalies and guarantees at-least-once Kafka delivery with idempotent retry safety.
- **Negative / Risks:** Adds an outbox table relay loop and requires idempotent downstream consumers.
- **Mitigation:** Include deterministic `eventId` keys in every Kafka envelope and cap exponential backoff for webhook retries.
