"""
main.py  —  IDRS
Intelligent Data Retrieval System
Terminal-based NLP → SQL query interface
"""

import os
import sys

from nlp_to_sql import convert
from query_engine import run_query

# ──────────────────────────────────────────────────────────────
# Display helpers
# ──────────────────────────────────────────────────────────────

SEPARATOR   = "=" * 70
THIN_SEP    = "-" * 70
COL_SEP     = " │ "
MAX_COL_W   = 25          # max characters per column cell


def _truncate(value: str, width: int) -> str:
    return value if len(value) <= width else value[:width - 1] + "…"


def display_result(result):
    """Render a query result to the terminal."""

    # Error / no-data string
    if isinstance(result, str):
        print(f"\n  ℹ  {result}")
        return

    # Single aggregation number
    if isinstance(result, (int, float)):
        print(f"\n  ✔  Result : {result:,}")
        return

    # Table result
    if isinstance(result, dict):
        columns = result["columns"]
        rows    = result["rows"]

        # Calculate column widths
        col_widths = [
            min(MAX_COL_W, max(len(str(col)), max((len(str(r[i])) for r in rows), default=0)))
            for i, col in enumerate(columns)
        ]

        def fmt_row(values):
            return COL_SEP.join(
                _truncate(str(v), col_widths[i]).ljust(col_widths[i])
                for i, v in enumerate(values)
            )

        header  = fmt_row([c.upper() for c in columns])
        divider = "-+-".join("-" * w for w in col_widths)

        print(f"\n{THIN_SEP}")
        print(f"  {header}")
        print(f"  {divider}")
        for row in rows:
            print(f"  {fmt_row(row)}")
        print(THIN_SEP)
        print(f"  Total rows : {len(rows)}")


# ──────────────────────────────────────────────────────────────
# Help / example queries
# ──────────────────────────────────────────────────────────────

SAMPLE_QUERIES = {
    "Customers": [
        "Show all customers",
        "Customers from Canada",
        "Customers from India",
        "Customers who joined in 2023",
        "How many customers are there?",
        "Count of customers by country",
        "Customer Alice",
        "Customers sorted by name",
        "Customers sorted by country",
    ],
    "Orders": [
        "Show all orders",
        "How many orders are there?",
        "Total sales",
        "Average order amount",
        "Highest order amount",
        "Orders above 300",
        "Orders below 100",
        "Orders on 2024-03-10",
        "Orders before 2024-02-01",
        "Orders after 2024-04-01",
        "Orders between 2024-01-01 and 2024-03-31",
        "Orders in March 2024",
        "Orders sorted by amount descending",
        "Orders sorted by date",
        "Pending orders",
        "Completed orders",
        "Cancelled orders",
        "How many completed orders?",
        "Orders of Alice",
        "Orders placed by customers from USA",
        "Orders of customers from Canada",
        "Top 5 orders",
        "Total sales by country",
    ],
    "Customers + Orders": [
        "Show customer name and order amount",
        "Top 5 customers",
        "Top 10 customers",
        "Customers with total purchase above 500",
        "How many orders per customer?",
    ],
    "Products": [
        "Show all products",
        "Products in Electronics",
        "Products in Clothing",
        "Products in Books",
        "Products in Sports",
        "Products above 100",
        "Products below 50",
        "Most expensive product",
        "Cheapest product",
        "Products sorted by price descending",
        "Best selling products",
    ],
}


def show_help():
    print(f"\n{SEPARATOR}")
    print("  IDRS — Sample Query Guide")
    print(SEPARATOR)
    for category, queries in SAMPLE_QUERIES.items():
        print(f"\n  ▶  {category}")
        for q in queries:
            print(f"       • {q}")
    print(f"\n{SEPARATOR}")
    print("  Commands:  'help' — show this guide  |  'exit' — quit")
    print(SEPARATOR)


# ──────────────────────────────────────────────────────────────
# Main loop
# ──────────────────────────────────────────────────────────────

def main():
    # Banner
    print(f"\n{SEPARATOR}")
    print("      IDRS — Intelligent Data Retrieval System")
    print("      Powered by Rule-Based NLP + SQLite")
    print(SEPARATOR)
    print("  Ask questions in plain English about customers, orders,")
    print("  products, and more.  Type 'help' for examples, 'exit' to quit.")
    print(SEPARATOR)

    while True:
        try:
            question = input("\n  Your question : ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n  Goodbye!")
            sys.exit(0)

        if not question:
            continue

        if question.lower() in ("exit", "quit", "bye"):
            print(f"\n  Thank you for using IDRS. Goodbye!\n")
            break

        if question.lower() in ("help", "?", "h"):
            show_help()
            continue

        # ── NLP → SQL ──────────────────────────────────────────
        sql = convert(question)

        if sql == "UNKNOWN":
            print("\n  ✘  Sorry, I could not understand your question.")
            print("     Type 'help' to see supported query examples.")
            continue

        print(f"\n  Generated SQL:")
        print(f"  {THIN_SEP}")
        # indent multi-line SQL nicely
        for line in sql.strip().splitlines():
            print(f"    {line.strip()}")
        print(f"  {THIN_SEP}")

        # ── Execute ────────────────────────────────────────────
        result = run_query(sql)

        print("\n  Query Result:")
        display_result(result)


if __name__ == "__main__":
    main()
