# ADR-0003: Sub-1GB VPS Memory Budgeting & Process Isolation

- **Status:** Accepted
- **Date:** 2026-12-16
- **Author:** Khang Nguyen (Solution Architect, Geometal)
- **Domain:** Infrastructure & FinOps

## Context

Geometal's production host runs on a cost-efficient **957 MB RAM** Linux VPS serving Nginx TLS termination, PostgreSQL, the Rust Axum core, Python FastAPI AI/MCP services, and five frontend apps. Without strict memory budgeting, OOM-killer events can destabilize the database or reverse proxy.

## Decision Drivers

- Zero OOM-killer events under normal traffic spikes.
- Deterministic startup memory ceiling per runtime.
- Offloading CPU/RAM-heavy developer utilities from the server to the client browser.

## Considered Options

1. **Scale vertically to 4–8 GB RAM immediately**
2. **Enforce strict memory budgets + static Rust binaries + browser-side WASM offload**

## Decision

Allocate an explicit memory ceiling across processes and offload all 14 developer tools to client-side WebAssembly:

| Component | Target Memory Budget | Architectural Mechanism |
| :--- | :---: | :--- |
| Nginx + TLS + Static Bundles | `< 40 MB` | Pre-compressed static Vite/React assets |
| Rust Axum Core (`musl` static) | `< 30 MB` | Zero-GC runtime, bounded SQLx pool (`max_connections`) |
| Python FastAPI (`uvicorn` single worker) | `~140 MB` | Lazy AI client init, streaming SSE responses |
| PostgreSQL | `~220 MB` | Tuned `shared_buffers` & `work_mem`, GIN FTS index |
| 14 Developer Tools | `0 MB` (server) | Executed 100% in user browser via Rust WASM |

## Consequences

- **Positive:** Entire multi-subdomain platform runs comfortably under ~500–600 MB steady-state RAM with generous headroom.
- **Negative / Risks:** Heavy concurrent Python ML workloads cannot live inside the main web worker.
- **Mitigation:** Delegate heavy inference externally and keep server-side AI strictly API/RAG-streaming based.
