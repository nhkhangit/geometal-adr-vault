# ADR-0007: Dual-Path Streaming & Low-Latency Online ML Serving

- **Status:** Accepted
- **Date:** 2026-12-17
- **Author:** Khang Nguyen (Technical Lead -> Solution Architect)
- **Domain:** Data Engineering & Real-Time ML Systems

## Context

High-throughput scoring and anomaly monitoring require two conflicting capabilities: sub-second rule evaluation over sliding event windows and rich multi-month historical aggregations for gradient-boosted tree models (`XGBoost`). Running heavy batch joins inline on synchronous API threads violates latency SLAs.

```mermaid
flowchart LR
    Kafka["Kafka Events"] --> Flink["Keyed Sliding Windows\n(Apache Flink Pattern)"]
    Flink --> Scorer["Online ML Scorer + Rules"]
    Kafka --> Batch["PySpark Cold Path"] --> Store["Precomputed Entity Baselines"]
    Store -.-> Scorer
```

## Decision

Split processing into a **Hot Path** (stateful keyed sliding windows + online tree inference) and a **Cold Path** (PySpark batch feature pipelines computing historical baselines asynchronously), documented in `realtime-streaming-ml-blueprint`.

## Consequences

- **Positive:** Predictable low-latency online scoring decoupled from heavy historical aggregations.
- **Negative / Risks:** Potential training-serving skew between batch and streaming feature definitions.
- **Mitigation:** Share deterministic feature normalization contracts across batch and online pipelines.
