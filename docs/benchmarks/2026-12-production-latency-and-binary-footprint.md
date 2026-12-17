# Production Latency & Binary Footprint Benchmark (2026-12)

- **Measured On:** `2026-12-17`
- **Target Ecosystem:** Live production subdomains (`*.geometal.store`) & compiled release artifacts
- **Author:** Khang Nguyen (Solution Architect, Geometal)

---

## 1. Live Production HTTPS Latency (5 Sequential Probes / Endpoint)

Measured from client workstation over TLS (`HTTP/1.1` / HTTPS edge via Nginx) across 5 consecutive requests per subdomain (first request includes cold TLS handshake):

| Subdomain | Bounded Context | HTTP Status | Min | p50 (Median) | Max (Cold TLS) | Avg |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| [`arch.geometal.store`](https://arch.geometal.store) | Visual System Architecture & ADRs | `200` | `29 ms` | **`35 ms`** | `214 ms` | `69.6 ms` |
| [`tools.geometal.store`](https://tools.geometal.store) | 14 Local-First Rust WASM Tools | `200` | `34 ms` | **`36 ms`** | `235 ms` | `75.2 ms` |
| [`geometal.store`](https://geometal.store) | Main Portal & 3D System Topology | `200` | `34 ms` | **`37 ms`** | `247 ms` | `78.2 ms` |
| [`insight.geometal.store`](https://insight.geometal.store) | InsightManager + 28 MCP Tools | `200` | `54 ms` | **`59 ms`** | `253 ms` | `96.8 ms` |
| [`docs.geometal.store`](https://docs.geometal.store) | Technical Docs & Design Patterns | `200` | `62 ms` | **`65 ms`** | `423 ms` | `136.4 ms` |

---

## 2. Compiled Release Artifact Footprints

| Artifact | Target / Scope | Measured Size | Architectural Takeaway |
| :--- | :--- | :---: | :--- |
| `app-server` (Production Rust Core) | `x86_64-unknown-linux-musl` (`--release`) | **`13.20 MB`** (`13,840,688 B`) | Single static Linux binary with zero runtime dependencies |
| `wasm_workbench_bg.wasm` (14 Tools) | `wasm32-unknown-unknown` (`wasm-pack --release`) | **`461.7 KB`** (`472,802 B`) | Full 14-tool suite + `22.6 KB` (`23,143 B`) JS glue |
| `wasm_dev_workbench.wasm` (3 OSS Tools) | `wasm32-unknown-unknown` (`--release`) | **`189 KB`** | Minimal open-source reference crate in `wasm-dev-workbench` |

---

## 3. Reproducible Measurement Script (PowerShell)

```powershell
foreach ($u in @(
  "https://arch.geometal.store",
  "https://tools.geometal.store",
  "https://geometal.store",
  "https://insight.geometal.store",
  "https://docs.geometal.store"
)) {
  $times = @()
  for ($i = 0; $i -lt 5; $i++) {
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    $r = Invoke-WebRequest -Uri $u -UseBasicParsing -TimeoutSec 10
    $sw.Stop()
    $times += $sw.ElapsedMilliseconds
  }
  $sorted = $times | Sort-Object
  $avg = [math]::Round(($times | Measure-Object -Average).Average, 1)
  Write-Output "$u | HTTP $($r.StatusCode) | min:$($sorted[0])ms | p50:$($sorted[2])ms | max:$($sorted[4])ms | avg:${avg}ms"
}
```
