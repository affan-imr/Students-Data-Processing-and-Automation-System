"""
Processing Module
-----------------
Organizes, filters, transforms, and summarizes student data.
All functions accept plain Python lists/dicts and return processed results.
"""


# ---------------------------------------------------------------------------
# Grade helpers
# ---------------------------------------------------------------------------

GRADE_POINTS = {"A": 4.0, "B": 3.0, "C": 2.0, "D": 1.0, "F": 0.0}


def calculate_average(scores: list[float]) -> float:
    """Return the mean of a list of numeric scores, or 0.0 for an empty list."""
    if not scores:
        return 0.0
    return round(sum(scores) / len(scores), 2)


def assign_grade(average: float) -> str:
    """
    Convert a numeric average (0–100) to a letter grade.

    90–100 → A, 80–89 → B, 70–79 → C, 60–69 → D, below 60 → F
    """
    if average >= 90:
        return "A"
    elif average >= 80:
        return "B"
    elif average >= 70:
        return "C"
    elif average >= 60:
        return "D"
    else:
        return "F"


# ---------------------------------------------------------------------------
# Record enrichment
# ---------------------------------------------------------------------------

def enrich_student_records(records: list[dict]) -> list[dict]:
    """
    Add computed fields to each student record:
      - average_marks  : mean of math, science, english
      - computed_grade : letter grade derived from average_marks
      - status         : 'Pass' or 'Fail' (pass threshold = 60)
      - attendance_status: 'Good' (>=75) or 'Low'

    Args:
        records: Raw student records from the CSV reader.

    Returns:
        New list of enriched dicts (originals are not mutated).
    """
    enriched = []
    for rec in records:
        student = dict(rec)  # copy so we don't mutate the original

        math    = float(student.get("math", 0))
        science = float(student.get("science", 0))
        english = float(student.get("english", 0))
        attendance = float(student.get("attendance", 0))

        avg = calculate_average([math, science, english])
        student["average_marks"]    = avg
        student["computed_grade"]   = assign_grade(avg)
        student["status"]           = "Pass" if avg >= 60 else "Fail"
        student["attendance_status"] = "Good" if attendance >= 75 else "Low"

        enriched.append(student)

    return enriched


# ---------------------------------------------------------------------------
# Filtering
# ---------------------------------------------------------------------------

def filter_by_grade(records: list[dict], grade: str) -> list[dict]:
    """Return only records whose computed_grade matches the given letter."""
    grade = grade.upper()
    return [r for r in records if r.get("computed_grade", "").upper() == grade]


def filter_by_status(records: list[dict], status: str) -> list[dict]:
    """Return records filtered by 'Pass' or 'Fail' status."""
    return [r for r in records if r.get("status", "").lower() == status.lower()]


def filter_low_attendance(records: list[dict], threshold: float = 75.0) -> list[dict]:
    """Return students whose attendance is below the given threshold."""
    return [r for r in records if float(r.get("attendance", 0)) < threshold]


def search_by_name(records: list[dict], name: str) -> list[dict]:
    """Case-insensitive partial name search."""
    name_lower = name.lower()
    return [r for r in records if name_lower in r.get("name", "").lower()]


# ---------------------------------------------------------------------------
# Summaries
# ---------------------------------------------------------------------------

def generate_summary(records: list[dict]) -> dict:
    """
    Produce a class-level summary report.

    Returns a dict with:
      - total_students
      - pass_count / fail_count
      - average_class_score
      - grade_distribution  : {A: n, B: n, ...}
      - top_student         : name of highest-average student
      - low_attendance_count: students with attendance < 75
    """
    if not records:
        return {"error": "No records to summarise."}

    averages    = [float(r.get("average_marks", 0)) for r in records]
    pass_count  = sum(1 for r in records if r.get("status") == "Pass")
    fail_count  = len(records) - pass_count

    grade_dist: dict[str, int] = {}
    for r in records:
        g = r.get("computed_grade", "?")
        grade_dist[g] = grade_dist.get(g, 0) + 1

    top = max(records, key=lambda r: float(r.get("average_marks", 0)))
    low_att = sum(1 for r in records if r.get("attendance_status") == "Low")

    return {
        "total_students":       len(records),
        "pass_count":           pass_count,
        "fail_count":           fail_count,
        "average_class_score":  calculate_average(averages),
        "grade_distribution":   grade_dist,
        "top_student":          top.get("name", "N/A"),
        "low_attendance_count": low_att,
    }


# ---------------------------------------------------------------------------
# Updating
# ---------------------------------------------------------------------------

def update_student_marks(records: list[dict],
                         student_id: str,
                         math: float | None = None,
                         science: float | None = None,
                         english: float | None = None) -> list[dict]:
    """
    Update one or more subject marks for a student identified by student_id.
    Re-computes average, grade, and status after the update.

    Returns the updated list of records.
    """
    updated = False
    for rec in records:
        if rec.get("student_id") == student_id:
            if math    is not None: rec["math"]    = str(math)
            if science is not None: rec["science"] = str(science)
            if english is not None: rec["english"] = str(english)
            updated = True
            break

    if not updated:
        print(f"[processing] WARNING: Student ID '{student_id}' not found.")
        return records

    # Re-enrich the single updated record
    return enrich_student_records(records)
