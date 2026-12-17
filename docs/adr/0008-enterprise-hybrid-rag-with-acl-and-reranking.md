# ADR-0008: Enterprise Hybrid RAG with Scalar ACLs & Reranking

- **Status:** Accepted
- **Date:** 2026-12-17
- **Author:** Khang Nguyen (Technical Lead -> Solution Architect)
- **Domain:** Enterprise GenAI & Information Security

## Context

Enterprise document assistants ingest heterogeneous internal files (PDF, DOCX, XLSX) across departments with strict access boundaries. Naive semantic vector search alone risks two failure modes: cross-department data leakage via post-filtering truncation and missed exact identifiers/acronyms.

```mermaid
flowchart LR
    Q["User Query + Dept ACL"] --> Filter["Pre-Filter Scalar ACL\n(Milvus Partition/Expr)"]
    Filter --> RRF["Dense + Lexical Hybrid RRF"]
    RRF --> Rerank["Top-N Reranker"]
    Rerank --> Bedrock["Multi-Model Bedrock Router"]
```

## Decision

Enforce **scalar ACL pre-filtering** (`department_acl`) prior to vector/lexical Reciprocal Rank Fusion (RRF), apply top-N reranking before multi-model LLM routing, and track citation hit rates alongside user feedback (`enterprise-rag-bedrock-milvus-kit`).

## Consequences

- **Positive:** Prevents unauthorized cross-department document exposure and improves precision on domain acronyms.
- **Negative / Risks:** Slightly higher retrieval latency from the extra reranking pass.
- **Mitigation:** Restrict reranking to a small candidate pool (top 15–25 fused passages) and route simple lookups to fast model tiers.
