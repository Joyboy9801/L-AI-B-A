# L-AI-B-A (Local AI Benchmarking Assistant)

A lightweight Python CLI profiler built to measure **tokens/second**, **prompt evaluation latency**, and **RAM usage** across locally served quantized LLMs via **Ollama** on CPU-only, low-RAM hardware.

Designed to evaluate real-world speed-versus-memory trade-offs for running local coding models (such as `Qwen2.5-Coder` 1.5B & 3B) within a **12 GB RAM** budget.

---

## Features
- **Automated Multi-Run Profiling:** Sends standardized prompts to each local Ollama model across multiple runs and averages metrics to reduce noise.
- **Process-Level Memory Tracking:** Monitors live RSS memory footprint for running Ollama processes alongside system RAM deltas via `psutil`.
- **Columnar Data Export:** Logs raw per-run metrics to both **CSV** (`benchmark_results.csv`) and **Parquet** (`benchmark_results.parquet`) using **Polars**.
- **Summary Reporting:** Prints a clean, sorted comparison table directly in the terminal.

---

## Tech Stack
- **Python 3**
- **Ollama** (Local HTTP Inference API)
- **Polars** (Data aggregation, CSV & Parquet pipelines)
- **psutil** (Process & system RAM profiling)
- **requests** (API communication)

---

## Project Structure
```text
L-AI-B-A/
├── benchmark.py               # Main CLI profiler script
├── requirements.txt           # Python dependencies
├── benchmark_results.csv      # Generated raw run metrics (CSV)
├── benchmark_results.parquet  # Generated raw run metrics (Parquet)
├── .gitignore
└── README.md
```

---

## Setup & Usage

### 1. Install Ollama
Download and install Ollama for Windows, macOS, or Linux from the official site:  
[Download Ollama](https://ollama.com/download)

Verify Ollama is installed and recognized:
```bash
ollama --version
```

### 2. Clone the Repository
```bash
git clone [https://github.com/Joyboy9801/L-AI-B-A.git](https://github.com/Joyboy9801/L-AI-B-A.git)
```

Navigate into the project folder:
```bash
cd L-AI-B-A
```

### 3. Install Python Dependencies
```bash
python -m pip install -r requirements.txt
```

Or install directly without `requirements.txt`:
```bash
python -m pip install requests psutil polars
```

### 4. Pull the Models
Ensure Ollama is running in the background (`http://localhost:11434`), then pull each model:

```bash
ollama pull qwen2.5-coder:1.5b
```

```bash
ollama pull qwen2.5-coder:3b
```

Verify both models are downloaded:
```bash
ollama list
```

### 5. Run the Benchmarker
```bash
python benchmark.py
```

### 6. Output Files
After execution completes, you will see:
- `benchmark_results.csv` — per-run metrics in CSV format
- `benchmark_results.parquet` — columnar log exported via Polars
- Terminal summary table comparing average `tokens/sec`, prompt latency, and peak Ollama RAM usage

---

## Benchmark Results

**Test Environment:**
- **OS:** Windows
- **CPU:** Intel Core i3-1115G4 (11th Gen, CPU-only inference)
- **RAM:** 12 GB
- **Runs per Model:** 3

| Model | Avg Tokens / Sec | Avg Prompt Latency (ms) | Peak Ollama RAM (MB) |
| :--- | :---: | :---: | :---: |
| `qwen2.5-coder:1.5b` | *paste value* | *paste value* | *paste value* |
| `qwen2.5-coder:3b` | *paste value* | *paste value* | *paste value* |

---

## Output Metrics Explained
- **`tokens_per_sec`:** Generation throughput (`eval_count / eval_duration`).
- **`prompt_eval_ms`:** Time taken by the model to process and evaluate the input prompt before generating tokens.
- **`ollama_ram_after_mb`:** Total Resident Set Size (RSS) memory consumed by active Ollama processes after inference.
- **`system_ram_delta_mb`:** Change in overall system memory usage during the request.

---

## Author
**Jai Parthasarathy M**  
[GitHub](https://github.com/Joyboy9801) · [LinkedIn](https://www.linkedin.com/in/jaiparthasarathy-m-33171338a)