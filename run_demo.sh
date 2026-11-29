#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

if ! command -v python >/dev/null 2>&1; then
  echo "python is not on PATH. Activate your virtual environment and try again." >&2
  exit 1
fi

if ! python -m streamlit --version >/dev/null 2>&1; then
  echo "Dependencies are missing. Run: python -m pip install -r requirements.txt" >&2
  exit 1
fi

mkdir -p logs

cleanup() {
  trap - INT TERM EXIT
  echo "Stopping dashboard and Spark stream..."
  [[ -n "${GENERATOR_PID:-}" ]] && kill "$GENERATOR_PID" 2>/dev/null || true
  [[ -n "${STREAMLIT_PID:-}" ]] && kill "$STREAMLIT_PID" 2>/dev/null || true
  [[ -n "${SPARK_PID:-}" ]] && kill -INT "$SPARK_PID" 2>/dev/null || true
  [[ -n "${STREAMLIT_PID:-}" ]] && wait "$STREAMLIT_PID" 2>/dev/null || true
  [[ -n "${SPARK_PID:-}" ]] && wait "$SPARK_PID" 2>/dev/null || true
  [[ -n "${GENERATOR_PID:-}" ]] && wait "$GENERATOR_PID" 2>/dev/null || true
}
trap cleanup INT TERM EXIT

echo "Starting Spark streaming backend..."
python src/streaming_file.py >logs/spark.log 2>&1 &
SPARK_PID=$!

echo "Starting Streamlit dashboard..."
python -m streamlit run app.py --server.headless true >logs/streamlit.log 2>&1 &
STREAMLIT_PID=$!

echo "Waiting for Spark to start before generating orders..."
sleep 8
if ! kill -0 "$SPARK_PID" 2>/dev/null; then
  echo "Spark stream exited. See logs/spark.log" >&2
  exit 1
fi

echo "Generating order batches..."
python src/generate_orders.py >logs/generator.log 2>&1 &
GENERATOR_PID=$!

echo "Demo is running. Open http://localhost:8501"
echo "Logs: logs/spark.log, logs/streamlit.log, logs/generator.log"
echo "Press Ctrl+C to stop the dashboard and stream."

wait "$STREAMLIT_PID"
