import pandas as pd
import numpy as np
import yaml
import argparse
import json
import logging
import os
import time

# ==========================
# START TIMER
# ==========================

start_time = time.time()

# ==========================
# COMMAND LINE ARGUMENTS
# ==========================

parser = argparse.ArgumentParser()

parser.add_argument("--input", required=True)
parser.add_argument("--config", required=True)
parser.add_argument("--output", required=True)
parser.add_argument("--log-file", required=True)

args = parser.parse_args()

# ==========================
# LOGGING CONFIGURATION
# ==========================

logging.basicConfig(
    filename=args.log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("Job Started")

version = "v1"

try:

    # ==========================
    # LOAD CONFIG
    # ==========================

    with open(args.config, "r") as f:
        config = yaml.safe_load(f)

    required_fields = ["seed", "window", "version"]

    for field in required_fields:
        if field not in config:
            raise ValueError(f"Missing config field: {field}")

    seed = config["seed"]
    window = config["window"]
    version = config["version"]

    np.random.seed(seed)

    logging.info(
        f"Config Loaded and Validated: seed={seed}, window={window}, version={version}"
    )

    # ==========================
    # CHECK FILE EXISTS
    # ==========================

    if not os.path.exists(args.input):
        raise FileNotFoundError("Input file not found")

    # ==========================
    # LOAD CSV
    # ==========================

    try:

        df = pd.read_csv(args.input)

        # Handle malformed CSV
        if len(df.columns) == 1:

            header = df.columns[0].split(",")

            split_rows = df.iloc[:, 0].str.split(",", expand=True)

            split_rows.columns = header

            df = split_rows

    except Exception:
        raise ValueError("Invalid CSV format")

    # ==========================
    # VALIDATION
    # ==========================

    if df.empty:
        raise ValueError("CSV file is empty")

    if "close" not in df.columns:
        raise ValueError("Missing required column: close")

    # ==========================
    # CONVERT CLOSE TO NUMERIC
    # ==========================

    df["close"] = pd.to_numeric(
        df["close"],
        errors="coerce"
    )

    df = df.dropna(subset=["close"])

    if len(df) == 0:
        raise ValueError("No valid close values found")

    logging.info(f"Rows Loaded: {len(df)}")

    # ==========================
    # ROLLING MEAN
    # ==========================

    df["rolling_mean"] = (
        df["close"]
        .rolling(window=window)
        .mean()
    )

    logging.info("Rolling Mean Computed")

    # ==========================
    # SIGNAL GENERATION
    # ==========================

    df["signal"] = np.where(
        df["close"] > df["rolling_mean"],
        1,
        0
    )

    logging.info("Signals Generated")

    # ==========================
    # METRICS
    # ==========================

    rows_processed = int(len(df))

    signal_rate = float(df["signal"].mean())

    latency_ms = int(
        (time.time() - start_time) * 1000
    )

    metrics = {
        "version": version,
        "rows_processed": rows_processed,
        "metric": "signal_rate",
        "value": round(signal_rate, 4),
        "latency_ms": latency_ms,
        "seed": seed,
        "status": "success"
    }

    # ==========================
    # WRITE METRICS
    # ==========================

    with open(args.output, "w") as f:
        json.dump(metrics, f, indent=2)

    logging.info(f"Metrics Summary: {metrics}")
    logging.info("Job Completed Successfully")

    print(json.dumps(metrics, indent=2))

except Exception as e:

    error_json = {
        "version": version,
        "status": "error",
        "error_message": str(e)
    }

    with open(args.output, "w") as f:
        json.dump(error_json, f, indent=2)

    logging.exception("Job Failed")

    print(json.dumps(error_json, indent=2))

    exit(1)