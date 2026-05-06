"""
File Input Module
-----------------
Handles reading data from CSV and JSON files.
Provides clean, validated data to other modules.
"""

import csv
import json
import os


def read_csv(filepath: str) -> list[dict]:
    """
    Read a CSV file and return a list of row dictionaries.

    Args:
        filepath: Path to the CSV file.

    Returns:
        List of dicts where each dict represents one row.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file is empty or malformed.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"CSV file not found: {filepath}")

    records = []
    try:
        with open(filepath, newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                # Strip whitespace from all string values
                cleaned = {k.strip(): v.strip() for k, v in row.items()}
                records.append(cleaned)
    except csv.Error as e:
        raise ValueError(f"Error reading CSV file '{filepath}': {e}")

    if not records:
        raise ValueError(f"CSV file is empty: {filepath}")

    print(f"[file_input] Loaded {len(records)} records from '{filepath}'")
    return records


def read_json(filepath: str) -> dict | list:
    """
    Read a JSON file and return its contents.

    Args:
        filepath: Path to the JSON file.

    Returns:
        Parsed JSON content (dict or list).

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file contains invalid JSON.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"JSON file not found: {filepath}")

    try:
        with open(filepath, encoding="utf-8") as jsonfile:
            data = json.load(jsonfile)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in file '{filepath}': {e}")

    print(f"[file_input] Loaded JSON data from '{filepath}'")
    return data


def validate_student_record(record: dict) -> bool:
    """
    Check that a student record has all required fields with valid values.

    Args:
        record: A single student row dict.

    Returns:
        True if valid, False otherwise.
    """
    required_fields = ["student_id", "name", "age", "grade", "attendance",
                       "math", "science", "english"]

    for field in required_fields:
        if field not in record or record[field] == "":
            print(f"[file_input] WARNING: Missing field '{field}' in record: {record}")
            return False

    # Numeric fields must be convertible to numbers
    numeric_fields = ["age", "attendance", "math", "science", "english"]
    for field in numeric_fields:
        try:
            float(record[field])
        except ValueError:
            print(f"[file_input] WARNING: Non-numeric value in '{field}': {record[field]}")
            return False

    return True
