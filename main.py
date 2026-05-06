"""
Student Data Processing and Automation System
=============================================
Entry point — runs a full end-to-end pipeline:

  1. Load student CSV and task JSON data
  2. Validate and enrich records
  3. Display summaries and filtered views
  4. Convert formats (CSV ↔ JSON)
  5. Generate text and JSON reports
  6. Back up source files
  7. Save processed output

Run from the project root:
    python main.py
"""

import os
import sys

# Allow imports from the project root when running directly
sys.path.insert(0, os.path.dirname(__file__))

from modules.file_input  import read_csv, read_json, validate_student_record
from modules.processing  import (enrich_student_records, generate_summary,
                                  filter_by_grade, filter_by_status,
                                  filter_low_attendance, search_by_name,
                                  update_student_marks)
from modules.automation  import (csv_to_json, json_to_csv,
                                  generate_text_report, generate_json_report,
                                  batch_backup, run_pipeline)
from modules.output      import (save_to_csv, save_to_json,
                                  save_filtered_results,
                                  print_table, print_summary)
from modules.debugging   import (get_logger, validate_file_path,
                                  validate_score, write_error_report)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR    = os.path.dirname(__file__)
DATA_DIR    = os.path.join(BASE_DIR, "data")
OUTPUT_DIR  = os.path.join(BASE_DIR, "output")
BACKUP_DIR  = os.path.join(BASE_DIR, "data", "backups")
LOG_DIR     = os.path.join(BASE_DIR, "logs")

STUDENTS_CSV  = os.path.join(DATA_DIR, "students.csv")
TASKS_JSON    = os.path.join(DATA_DIR, "tasks.json")

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Pipeline steps (each is a standalone function for clarity)
# ---------------------------------------------------------------------------

def step_load_and_validate() -> tuple[list[dict], dict]:
    """Load CSV + JSON, validate records, return (students, tasks)."""
    logger.info("── Step 1: Loading data ──")

    validate_file_path(STUDENTS_CSV, ".csv")
    validate_file_path(TASKS_JSON,   ".json")

    raw_students = read_csv(STUDENTS_CSV)
    tasks_data   = read_json(TASKS_JSON)

    # Validate each student record; collect errors
    errors = []
    valid_students = []
    for rec in raw_students:
        if validate_student_record(rec):
            valid_students.append(rec)
        else:
            errors.append(f"Invalid record skipped: {rec.get('student_id', '?')}")

    if errors:
        error_path = os.path.join(OUTPUT_DIR, "validation_errors.txt")
        write_error_report(errors, error_path)
        logger.warning("%d record(s) failed validation — see %s", len(errors), error_path)

    logger.info("Loaded %d valid student records.", len(valid_students))
    return valid_students, tasks_data


def step_enrich_and_display(raw_students: list[dict]) -> list[dict]:
    """Enrich records and print a summary + table."""
    logger.info("── Step 2: Enriching records ──")

    students = enrich_student_records(raw_students)
    summary  = generate_summary(students)

    print_summary(summary)
    print_table(
        students,
        columns=["student_id", "name", "average_marks",
                 "computed_grade", "status", "attendance"],
        title="All Students",
    )
    return students


def step_filter_and_display(students: list[dict]) -> None:
    """Demonstrate filtering capabilities."""
    logger.info("── Step 3: Filtering records ──")

    grade_a = filter_by_grade(students, "A")
    print_table(grade_a,
                columns=["student_id", "name", "average_marks", "attendance"],
                title="Grade A Students")

    failing = filter_by_status(students, "Fail")
    print_table(failing,
                columns=["student_id", "name", "average_marks", "status"],
                title="Failing Students")

    low_att = filter_low_attendance(students, threshold=75)
    print_table(low_att,
                columns=["student_id", "name", "attendance", "attendance_status"],
                title="Low Attendance Students (< 75%)")

    found = search_by_name(students, "grace")
    print_table(found,
                columns=["student_id", "name", "average_marks"],
                title="Search: 'grace'")


def step_update_demo(students: list[dict]) -> list[dict]:
    """Show how to update a student's marks."""
    logger.info("── Step 4: Updating marks ──")

    print("\n[main] Updating S010 (Jack Davis) marks: math=65, science=70, english=68")
    students = update_student_marks(students, "S010", math=65, science=70, english=68)

    updated = [s for s in students if s["student_id"] == "S010"]
    print_table(updated,
                columns=["student_id", "name", "math", "science", "english",
                         "average_marks", "computed_grade", "status"],
                title="S010 After Update")
    return students


def step_save_output(students: list[dict], summary: dict) -> None:
    """Save processed data and reports to the output directory."""
    logger.info("── Step 5: Saving output ──")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Full processed dataset
    save_to_csv(students,  os.path.join(OUTPUT_DIR, "processed_students.csv"))
    save_to_json(students, os.path.join(OUTPUT_DIR, "processed_students.json"))

    # Filtered subsets
    save_filtered_results(filter_by_grade(students, "A"),  "grade_A",  OUTPUT_DIR)
    save_filtered_results(filter_by_status(students, "Fail"), "failing", OUTPUT_DIR)

    # Reports
    generate_text_report(summary, students,
                         os.path.join(OUTPUT_DIR, "class_report.txt"))
    generate_json_report(summary, students,
                         os.path.join(OUTPUT_DIR, "class_report.json"))


def step_format_conversion() -> None:
    """Convert between CSV and JSON formats."""
    logger.info("── Step 6: Format conversion ──")

    csv_to_json(STUDENTS_CSV,
                os.path.join(OUTPUT_DIR, "students_converted.json"))
    json_to_csv(TASKS_JSON,
                os.path.join(OUTPUT_DIR, "tasks_converted.csv"))


def step_backup() -> None:
    """Back up source data files."""
    logger.info("── Step 7: Backing up data files ──")

    batch_backup([STUDENTS_CSV, TASKS_JSON], BACKUP_DIR)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    logger.info("╔══════════════════════════════════════════╗")
    logger.info("║  Student Data Processing & Automation    ║")
    logger.info("╚══════════════════════════════════════════╝")

    try:
        # 1. Load & validate
        raw_students, tasks_data = step_load_and_validate()

        # 2. Enrich & display
        students = step_enrich_and_display(raw_students)
        summary  = generate_summary(students)

        # 3. Filter demos
        step_filter_and_display(students)

        # 4. Update demo
        students = step_update_demo(students)
        summary  = generate_summary(students)   # refresh after update

        # 5. Save output
        step_save_output(students, summary)

        # 6. Format conversion
        step_format_conversion()

        # 7. Backup
        step_backup()

        logger.info("All steps completed successfully.")
        print("\n✓ Pipeline finished. Check the 'output/' folder for results.\n")

    except FileNotFoundError as e:
        logger.error("File error: %s", e)
        sys.exit(1)
    except ValueError as e:
        logger.error("Data error: %s", e)
        sys.exit(1)
    except Exception as e:
        logger.exception("Unexpected error: %s", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
