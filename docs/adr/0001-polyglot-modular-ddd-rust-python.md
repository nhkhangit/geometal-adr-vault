# ADR-0001: Polyglot Modular DDD with Rust Axum & Python FastAPI

- **Status:** Accepted
- **Date:** 2026-12-16
- **Author:** Khang Nguyen (Solution Architect, Geometal)
- **Domain:** Core System Architecture

## Context

The Geometal ecosystem serves five distinct bounded contexts (`portal`, `docs`, `arch`, `tools`, `insight`) on a lean single-VPS footprint (`< 1 GB RAM`). Pure Python monoliths struggle with sustained memory overhead and cold binary size for high-throughput read APIs, while rewriting LLM/RAG orchestration and 28 MCP tools in Rust slows AI iteration.

```mermaid
flowchart LR
    Nginx["Nginx Reverse Proxy"] --> Rust["Rust Axum Core (:8890)\nDocs · Arch · Search · JWT · Telemetry"]
    Nginx --> Python["Python FastAPI (:8888)\nAI RAG · Unified SSO · 28 MCP Tools"]
    Nginx --> Wasm["Browser Rust WASM\n14 Zero-Server Dev Tools"]
    Rust --> PG[("PostgreSQL\nShared Contracts")]
    Python --> PG
```

## Decision Drivers

- Strict isolation between bounded contexts (`domain -> application -> infrastructure -> interfaces`).
- Predictable `< 30 MB` RSS memory for core knowledge/architecture APIs.
- Rapid iteration speed for AI RAG pipelines and Model Context Protocol (MCP) tools.
- Ability to enable or disable individual modules via feature flags without breaking builds.

## Considered Options

1. **Pure Python Monolith (FastAPI only)**
2. **Polyglot Microservices per Subdomain (5+ separate containers/DBs)**
3. **Polyglot Modular DDD (Rust Axum #1 + Python FastAPI #2 sharing additive PostgreSQL contracts)**

## Decision

Adopt **Polyglot Modular DDD**:
- **Rust (`Axum` + `Tokio` + `SQLx` + Cargo feature flags)** owns high-concurrency knowledge/ADR APIs, full-text GIN search, JWT validation, telemetry, and client-side WASM tools.
- **Python (`FastAPI` + `module_registry.py`)** owns AI Architect RAG streaming, Unified OAuth/SSO issuance, and the 28-tool MCP runtime.
- Both runtimes enforce 4-layer DDD boundaries and communicate only through additive PostgreSQL contracts (`gm_articles`, `gm_ai_consent_logs`) and HTTP/SSE interfaces.

## Consequences

- **Positive:** Core Rust server compiles to a single lean Linux static binary (`< 30 MB` RAM) while Python accelerates AI/MCP delivery; modules toggle cleanly via Cargo features and `ENABLED_PY_MODULES`.
- **Negative / Risks:** Requires maintaining two toolchains (`cargo` + `python`) in CI/CD.
- **Mitigation:** Independent CI matrices verifying both feature-flag compilation and Python unit suites on every push.
