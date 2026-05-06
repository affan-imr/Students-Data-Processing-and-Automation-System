"""
Automation Module
-----------------
Automates repetitive file-based tasks:
  - CSV ↔ JSON conversion
  - Batch report generation
  - Automated backup of data files
  - Scheduled/repeated processing via a simple task runner
"""

import csv
import json
import os
import shutil
from datetime import datetime


# ---------------------------------------------------------------------------
# Format conversion
# ---------------------------------------------------------------------------

def csv_to_json(csv_filepath: str, json_filepath: str) -> None:
    """
    Convert a CSV file to a JSON file.

    Each CSV row becomes a JSON object in a top-level list.

    Args:
        csv_filepath : Source CSV path.
        json_filepath: Destination JSON path.
    """
    if not os.path.exists(csv_filepath):
        raise FileNotFoundError(f"Source CSV not found: {csv_filepath}")

    rows = []
    with open(csv_filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append({k.strip(): v.strip() for k, v in row.items()})

    _ensure_dir(json_filepath)
    with open(json_filepath, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=4)

    print(f"[automation] Converted '{csv_filepath}' → '{json_filepath}' "
          f"({len(rows)} records)")


def json_to_csv(json_filepath: str, csv_filepath: str) -> None:
    """
    Convert a JSON file (list of objects) to a CSV file.

    Args:
        json_filepath: Source JSON path (must contain a list of dicts).
        csv_filepath : Destination CSV path.
    """
    if not os.path.exists(json_filepath):
        raise FileNotFoundError(f"Source JSON not found: {json_filepath}")

    with open(json_filepath, encoding="utf-8") as f:
        data = json.load(f)

    # Accept either a bare list or {"key": [...]}
    if isinstance(data, dict):
        # Use the first list value found
        for v in data.values():
            if isinstance(v, list):
                data = v
                break

    if not isinstance(data, list) or not data:
        raise ValueError("JSON file must contain a non-empty list of objects.")

    _ensure_dir(csv_filepath)
    fieldnames = list(data[0].keys())
    with open(csv_filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in data:
            # Fill missing keys with empty string
            writer.writerow({k: row.get(k, "") for k in fieldnames})

    print(f"[automation] Converted '{json_filepath}' → '{csv_filepath}' "
          f"({len(data)} records)")


# ---------------------------------------------------------------------------
# Report generation
# ---------------------------------------------------------------------------

def generate_text_report(summary: dict, records: list[dict],
                         output_path: str) -> None:
    """
    Write a human-readable plain-text summary report to a file.

    Args:
        summary    : Dict produced by processing.generate_summary().
        records    : Enriched student records.
        output_path: Where to write the .txt report.
    """
    _ensure_dir(output_path)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = [
        "=" * 60,
        "       STUDENT DATA PROCESSING SYSTEM — REPORT",
        f"       Generated: {timestamp}",
        "=" * 60,
        "",
        "CLASS SUMMARY",
        "-" * 40,
        f"  Total Students      : {summary.get('total_students', 0)}",
        f"  Passed              : {summary.get('pass_count', 0)}",
        f"  Failed              : {summary.get('fail_count', 0)}",
        f"  Class Average Score : {summary.get('average_class_score', 0):.2f}",
        f"  Top Student         : {summary.get('top_student', 'N/A')}",
        f"  Low Attendance (<75): {summary.get('low_attendance_count', 0)}",
        "",
        "GRADE DISTRIBUTION",
        "-" * 40,
    ]

    for grade in ["A", "B", "C", "D", "F"]:
        count = summary.get("grade_distribution", {}).get(grade, 0)
        bar   = "█" * count
        lines.append(f"  {grade} : {bar} ({count})")

    lines += [
        "",
        "INDIVIDUAL STUDENT RECORDS",
        "-" * 40,
        f"  {'ID':<6} {'Name':<20} {'Avg':>5} {'Grade':>5} {'Status':>6} {'Att%':>5}",
        "  " + "-" * 52,
    ]

    for r in sorted(records, key=lambda x: float(x.get("average_marks", 0)),
                    reverse=True):
        lines.append(
            f"  {r.get('student_id',''):<6} "
            f"{r.get('name',''):<20} "
            f"{float(r.get('average_marks', 0)):>5.1f} "
            f"{r.get('computed_grade',''):>5} "
            f"{r.get('status',''):>6} "
            f"{float(r.get('attendance', 0)):>5.1f}"
        )

    lines += ["", "=" * 60, "END OF REPORT", "=" * 60]

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"[automation] Report written to '{output_path}'")


def generate_json_report(summary: dict, records: list[dict],
                         output_path: str) -> None:
    """Write the summary and records as a structured JSON report."""
    _ensure_dir(output_path)
    report = {
        "generated_at": datetime.now().isoformat(),
        "summary": summary,
        "students": records,
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4)
    print(f"[automation] JSON report written to '{output_path}'")


# ---------------------------------------------------------------------------
# Backup
# ---------------------------------------------------------------------------

def backup_file(source_path: str, backup_dir: str) -> str:
    """
    Copy a file to a backup directory, appending a timestamp to the filename.

    Args:
        source_path: File to back up.
        backup_dir : Directory where the backup will be stored.

    Returns:
        Full path of the created backup file.
    """
    if not os.path.exists(source_path):
        raise FileNotFoundError(f"Cannot back up missing file: {source_path}")

    os.makedirs(backup_dir, exist_ok=True)
    timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name  = os.path.basename(source_path)
    name, ext  = os.path.splitext(base_name)
    backup_name = f"{name}_{timestamp}{ext}"
    backup_path = os.path.join(backup_dir, backup_name)

    shutil.copy2(source_path, backup_path)
    print(f"[automation] Backed up '{source_path}' → '{backup_path}'")
    return backup_path


def batch_backup(file_paths: list[str], backup_dir: str) -> list[str]:
    """Back up multiple files in one call. Returns list of backup paths."""
    return [backup_file(fp, backup_dir) for fp in file_paths]


# ---------------------------------------------------------------------------
# Task runner
# ---------------------------------------------------------------------------

def run_pipeline(steps: list[dict]) -> None:
    """
    Execute a sequence of automation steps defined as dicts.

    Each step dict must have:
      - "name"   : human-readable label
      - "action" : callable
      - "args"   : list of positional arguments for the callable
      - "kwargs" : (optional) dict of keyword arguments

    Example:
        steps = [
            {"name": "Backup CSV", "action": backup_file,
             "args": ["data/students.csv", "data/backups"]},
        ]
    """
    print("\n[automation] ── Starting pipeline ──")
    for i, step in enumerate(steps, start=1):
        name   = step.get("name", f"Step {i}")
        action = step.get("action")
        args   = step.get("args", [])
        kwargs = step.get("kwargs", {})

        print(f"[automation] Step {i}: {name}")
        try:
            action(*args, **kwargs)
        except Exception as e:
            print(f"[automation] ERROR in step '{name}': {e}")
            raise

    print("[automation] ── Pipeline complete ──\n")


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _ensure_dir(filepath: str) -> None:
    """Create parent directories for a file path if they don't exist."""
    parent = os.path.dirname(filepath)
    if parent:
        os.makedirs(parent, exist_ok=True)
