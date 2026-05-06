"""
Output Module
-------------
Saves processed data and results to CSV and JSON files.
Also provides console display helpers for quick inspection.
"""

import csv
import json
import os
from datetime import datetime


# ---------------------------------------------------------------------------
# File writers
# ---------------------------------------------------------------------------

def save_to_csv(records: list[dict], output_path: str,
                fieldnames: list[str] | None = None) -> None:
    """
    Write a list of dicts to a CSV file.

    Args:
        records    : Data rows to write.
        output_path: Destination file path.
        fieldnames : Column order. If None, uses keys from the first record.

    Raises:
        ValueError: If records is empty.
    """
    if not records:
        raise ValueError("No records to write.")

    _ensure_dir(output_path)
    if fieldnames is None:
        fieldnames = list(records[0].keys())

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)

    print(f"[output] Saved {len(records)} records to '{output_path}'")


def save_to_json(data: dict | list, output_path: str, indent: int = 4) -> None:
    """
    Write a dict or list to a JSON file.

    Args:
        data       : Data to serialise.
        output_path: Destination file path.
        indent     : JSON indentation level.
    """
    _ensure_dir(output_path)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=indent, default=str)
    print(f"[output] Saved JSON data to '{output_path}'")


def save_filtered_results(records: list[dict], label: str,
                          output_dir: str = "output") -> None:
    """
    Convenience wrapper: save a filtered record set to both CSV and JSON,
    using a timestamped filename derived from `label`.

    Args:
        records   : Filtered student records.
        label     : Short description used in the filename (e.g. 'grade_A').
        output_dir: Directory to write files into.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = f"{label}_{timestamp}"

    save_to_csv(records,  os.path.join(output_dir, f"{base_name}.csv"))
    save_to_json(records, os.path.join(output_dir, f"{base_name}.json"))


# ---------------------------------------------------------------------------
# Console display helpers
# ---------------------------------------------------------------------------

def print_table(records: list[dict],
                columns: list[str] | None = None,
                title: str = "") -> None:
    """
    Print records as a formatted table to stdout.

    Args:
        records: List of dicts to display.
        columns: Columns to include. Defaults to all keys in the first record.
        title  : Optional heading printed above the table.
    """
    if not records:
        print("(no records to display)")
        return

    if columns is None:
        columns = list(records[0].keys())

    # Compute column widths
    widths = {col: len(col) for col in columns}
    for rec in records:
        for col in columns:
            widths[col] = max(widths[col], len(str(rec.get(col, ""))))

    sep  = "+-" + "-+-".join("-" * widths[c] for c in columns) + "-+"
    header = "| " + " | ".join(c.ljust(widths[c]) for c in columns) + " |"

    if title:
        print(f"\n{'─' * len(sep)}")
        print(f" {title}")
    print(sep)
    print(header)
    print(sep)
    for rec in records:
        row = "| " + " | ".join(
            str(rec.get(c, "")).ljust(widths[c]) for c in columns
        ) + " |"
        print(row)
    print(sep)
    print(f"  {len(records)} record(s)\n")


def print_summary(summary: dict) -> None:
    """Pretty-print a summary dict to stdout."""
    print("\n" + "=" * 45)
    print("  CLASS SUMMARY")
    print("=" * 45)
    for key, value in summary.items():
        if key == "grade_distribution":
            print(f"  {'Grade Distribution':<25}:")
            for grade, count in sorted(value.items()):
                print(f"      {grade} : {'█' * count} ({count})")
        else:
            label = key.replace("_", " ").title()
            print(f"  {label:<25}: {value}")
    print("=" * 45 + "\n")


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _ensure_dir(filepath: str) -> None:
    parent = os.path.dirname(filepath)
    if parent:
        os.makedirs(parent, exist_ok=True)
