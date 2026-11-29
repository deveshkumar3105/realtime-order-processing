# Real-Time Order Processing Mock

A small local Apache Spark Structured Streaming exercise. A Python generator writes order JSON files into `data/incoming/`. The streaming application reads those files as micro-batches and appends the records to Parquet files in `output/`, using `checkpoints/` to track streaming progress.

## Project layout

```text
realtime-order-processing-mock/
├── README.md
├── requirements.txt
├── checkpoints/                 # Structured Streaming recovery metadata
├── data/
│   └── incoming/                # Input JSON files
├── output/                      # Parquet output
└── src/
    ├── generate_orders.py       # Writes sample order JSON files
    ├── inspect_output.py        # Reads and prints the Parquet output
    └── streaming_file.py        # Structured Streaming consumer
```

The paths used by the scripts are resolved relative to the project directory, so commands can be run from the project root.

## Requirements

- Python 3.8 or later. Python 3.10 or 3.11 is a good choice for a local setup.
- Java 17 (JDK) with `JAVA_HOME` configured. PySpark 3.5 supports Java 8, 11, and 17; this project uses Java 17 in the setup instructions below.
- Python dependencies listed in `requirements.txt`.

See the [Apache Spark 3.5.3 PySpark installation guide](https://spark.apache.org/docs/3.5.3/api/python/getting_started/install.html) for Spark's compatibility and installation details.

### macOS setup

Install a Java 17 JDK if needed, then confirm Java is available:

```bash
java -version
```

If Java 17 is installed but `JAVA_HOME` is not set in zsh, add this to `~/.zshrc` and open a new terminal:

```bash
export JAVA_HOME=$(/usr/libexec/java_home -v 17)
export PATH="$JAVA_HOME/bin:$PATH"
```

Create and activate a virtual environment from the project root, then install the project dependency:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\\Scripts\\activate` instead of the `source` command. Keep Java 17 installed and available on `PATH`/`JAVA_HOME`.

## Run the demo

Activate the virtual environment from the project root, install dependencies, then run the all-in-one launcher:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
chmod +x run_demo.sh
./run_demo.sh
```

The launcher starts the Spark streaming consumer and Streamlit dashboard, then generates 20 orders. Open <http://localhost:8501>. Press **Ctrl+C** in the launcher terminal to stop the services; Spark receives an interrupt so it can save checkpoint progress. Logs are written under `logs/`.

On Windows, run the Spark consumer and dashboard in separate terminals using the commands in the sections below; `run_demo.sh` requires Bash.

## Run the dashboard separately

Install dependencies from `requirements.txt`, then start Streamlit from the project root:

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit. The dashboard reads incoming JSON files and Parquet output, and shows order totals, category and product counts, and recent records. Start the streaming consumer and generator in separate terminals as described above. Use **Refresh data** after new batches are written.

## Inspect the Parquet output

After files have been processed, run:

```bash
python src/inspect_output.py
```

The script prints the Parquet schema, rows, record count, and column names. Spark writes one or more `part-*.parquet` files; the number of part files is not guaranteed to equal the number of input files or micro-batches.

## Checkpoint and restart behavior

`checkpoints/` stores the query identity and progress logs Spark uses to resume this streaming query. Keep the checkpoint when restarting the same query if you want Spark to continue from its saved progress. A checkpoint belongs to this query and input source; do not share it with a different streaming query.

The generator reuses fixed filenames on every run. Spark's file source tracks files it has already processed and does not treat a rewrite of a previously seen path as a new file. Therefore, after a file name has been processed, rerunning the generator may overwrite that JSON without creating new streaming input. For a fresh streaming demonstration, use new file names for new records or start with a clean input/checkpoint/output state. Preserve or archive data before resetting state that you want to keep.

The generator assigns order IDs from the beginning each run, so IDs can repeat if new filenames are introduced without changing the generator's ID logic.

## Current scope

This is a local learning project. It reads JSON files, keeps `event_time` as a string, and writes records in append mode to Parquet. It does not yet parse event time into a timestamp or perform aggregations.
