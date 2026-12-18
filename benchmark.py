import time
import requests
import psutil
import polars as pl
from datetime import datetime

OLLAMA_URL = "http://localhost:11434/api/generate"

# Models to benchmark (make sure they are pulled via `ollama pull <model>`)
MODELS = [
    "qwen2.5-coder:1.5b",
    "qwen2.5-coder:3b",
]

PROMPT = "Write a concise Python function to check if a string is a palindrome."
NUM_RUNS = 3  # Runs per model for averaging


def get_ollama_ram_mb() -> float:
    """Returns total RSS memory (in MB) used by running Ollama processes."""
    total_bytes = 0
    for proc in psutil.process_iter(["name", "memory_info"]):
        try:
            name = (proc.info["name"] or "").lower()
            if "ollama" in name and proc.info["memory_info"]:
                total_bytes += proc.info["memory_info"].rss
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return round(total_bytes / (1024 * 1024), 2)


def benchmark_model(model: str, prompt: str, run_id: int) -> dict:
    """Sends a prompt to Ollama API and records speed and memory metrics."""
    ram_before = get_ollama_ram_mb()
    sys_ram_before = psutil.virtual_memory().used / (1024 * 1024)

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.2},
    }

    start_wall = time.perf_counter()
    response = requests.post(OLLAMA_URL, json=payload, timeout=180)
    response.raise_for_status()
    wall_time_s = time.perf_counter() - start_wall

    data = response.json()
    ram_after = get_ollama_ram_mb()
    sys_ram_after = psutil.virtual_memory().used / (1024 * 1024)

    # Ollama returns durations in nanoseconds
    eval_count = data.get("eval_count", 0)
    eval_duration_s = data.get("eval_duration", 1) / 1e9
    prompt_eval_ms = data.get("prompt_eval_duration", 0) / 1e6
    tokens_per_sec = round(eval_count / eval_duration_s, 2) if eval_duration_s > 0 else 0.0

    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "model": model,
        "run": run_id,
        "tokens_generated": eval_count,
        "tokens_per_sec": tokens_per_sec,
        "prompt_eval_ms": round(prompt_eval_ms, 2),
        "wall_time_s": round(wall_time_s, 2),
        "ollama_ram_before_mb": ram_before,
        "ollama_ram_after_mb": ram_after,
        "system_ram_delta_mb": round(sys_ram_after - sys_ram_before, 2),
    }


def main():
    results = []
    print("Starting Local LLM Benchmark...\n")

    for model in MODELS:
        print(f"--- Benchmarking: {model} ---")
        for run in range(1, NUM_RUNS + 1):
            try:
                metrics = benchmark_model(model, PROMPT, run)
                results.append(metrics)
                print(
                    f"Run {run}: {metrics['tokens_per_sec']} tok/s | "
                    f"Prompt Latency: {metrics['prompt_eval_ms']} ms | "
                    f"Ollama RAM: {metrics['ollama_ram_after_mb']} MB"
                )
            except requests.RequestException as e:
                print(f"Error benchmarking {model} (Run {run}): {e}")
        print()

    if not results:
        print("No results collected. Ensure Ollama is running and models are pulled.")
        return

    df = pl.DataFrame(results)

    # Save raw run data
    df.write_csv("benchmark_results.csv")
    df.write_parquet("benchmark_results.parquet")

    # Summary table grouped by model
    summary = (
        df.group_by("model")
        .agg(
            pl.col("tokens_per_sec").mean().round(2).alias("avg_tokens_per_sec"),
            pl.col("prompt_eval_ms").mean().round(2).alias("avg_prompt_eval_ms"),
            pl.col("ollama_ram_after_mb").max().round(2).alias("peak_ollama_ram_mb"),
        )
        .sort("avg_tokens_per_sec", descending=True)
    )

    print("=== Summary ===")
    print(summary)
    print("\nSaved benchmark_results.csv and benchmark_results.parquet")

if __name__ == "__main__":
    main()