# Primetrade.ai MLOps Assessment

## Objective

This project implements a reproducible MLOps-style batch processing pipeline in Python.

### Features

* Configuration management using YAML
* Dataset validation
* Rolling mean calculation on the close price
* Binary signal generation
* Structured metrics output in JSON format
* Detailed logging
* Dockerized execution

## Local Execution

Run the application using:

python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log

## Docker Build

docker build -t mlops-task .

## Docker Run

docker run --rm mlops-task

## Output Files

### metrics.json

Contains:

* version
* rows_processed
* signal_rate
* latency_ms
* seed
* status

### run.log

Contains execution logs including:

* Job start
* Configuration validation
* Dataset loading
* Rolling mean computation
* Signal generation
* Metrics summary
* Job completion status
