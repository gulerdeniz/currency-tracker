# Currency Tracker

## Version

Current version: **v1.0.1**

A Python-based currency tracking and reporting tool that fetches exchange rates from a public API, stores them in SQLite, and generates analytical reports.

## Features

- Fetches real-time exchange rates from a public API
- Stores rates in an SQLite database with unique constraints
- Uses UPSERT logic to prevent duplicate daily records
- Generates Excel reports including:
  - Top 10 strongest currencies relative to the base currency
  - Bottom 10 currencies relative to the base currency
- CLI support for selecting base currency
- Configurable logging levels
- Unit tests with pytest

---

## Tech Stack

- Python
- requests
- pandas
- SQLite
- openpyxl
- argparse
- logging
- pytest

---

## Project Structure

currency_tracker/
├── api.py
├── database.py
├── transform.py
├── reporting.py
├── main.py
├── tests/
│ ├── test_api.py
│ └── test_db.py
├── requirements.txt
└── README.md

## Architecture

The project is organized into separate layers:

## Module	Responsibility
- api.py	Handles communication with the exchange rate API
- database.py	Manages SQLite persistence and SQL queries
- transform.py	Converts API payloads into database rows
- reporting.py	Prepares analytical reports and exports Excel files
- main.py	Orchestrates the full pipeline

## Pipeline

The application follows a simple data pipeline:

API → Transform → Database → Reporting → Excel



## Installation

Create a virtual environment and install dependencies:


pip install -r requirements.txt


---

## Running Tests

Run the test suite using:


pytest


---

## Usage

Run the tracker from the command line:


python main.py --base TRY
python main.py --base USD --log-level DEBUG


Example output file:


report_2026-03-03_USD.xlsx
