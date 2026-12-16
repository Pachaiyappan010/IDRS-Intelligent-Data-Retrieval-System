# IDRS — Intelligent Data Retrieval System

A 100% offline, terminal-based Natural Language to SQL (NLP → SQL) query system built and tested on Ubuntu using Python and SQLite. Users can ask questions in plain English about customers, orders, products, and sales, and the system translates them into SQL queries and displays formatted results locally without requiring an internet connection or external APIs.

## Key Highlights
- **100% Offline Execution:** Runs locally using Python's standard library and an embedded SQLite database (`data.db`) with zero external API dependencies.
- **Built on Ubuntu:** Developed and verified on Ubuntu Linux.

## Tech Stack
- **OS:** Ubuntu Linux
- **Language:** Python 3 (Standard Library: `re`, `sqlite3`, `os`, `sys`)
- **Database:** SQLite (`data.db` with 5 relational tables: `customers`, `categories`, `products`, `orders`, `order_items`)

## Project Structure
- `main.py` — Command-line interface, sample query guide, and formatted table renderer
- `nlp_to_sql.py` — Rule-based regex NLP engine that converts English questions into SQL
- `query_engine.py` — Executes generated SQL against SQLite and handles errors/aggregations
- `schema.sql` — Database schema, indexes, and sample seed data
- `data.db` — Pre-populated SQLite database ready for immediate local testing

## How to Run (Ubuntu / Linux)
1. Clone or download this repository.
2. Open a terminal in the project folder and run:
   ```bash
   python3 main.py
3. Type any question (e.g., Top 5 customers, Total sales by country, Products in Electronics) or type help to see all supported examples.
