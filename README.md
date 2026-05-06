# Student Data Processing and Automation System

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

A Python-based system for reading, processing, filtering, and automating student data stored in **CSV** and **JSON** files — built using only the Python standard library.

---

## What It Does

- Reads student records from CSV and task data from JSON
- Computes averages, letter grades, pass/fail status, and attendance flags
- Filters students by grade, status, or attendance
- Searches students by name
- Updates marks and recomputes grades automatically
- Converts data between CSV and JSON formats
- Generates text and JSON reports
- Backs up source files with timestamps
- Logs all operations to a file with error handling throughout

---

## Project Structure

```
student_data_system/
├── data/
│   ├── students.csv          # Sample student records (10 students)
│   └── tasks.json            # Sample assignment/task data
├── modules/
│   ├── file_input.py         # Read and validate CSV / JSON files
│   ├── processing.py         # Filter, enrich, search, summarise data
│   ├── automation.py         # Format conversion, reports, backups
│   ├── debugging.py          # Logging, validation, error handling
│   └── output.py             # Save results and print formatted tables
├── main.py                   # Entry point — runs the full pipeline
├── .gitignore
└── README.md
```

---

## Requirements

- Python **3.10 or higher**
- No external libraries — uses only the standard library (`csv`, `json`, `logging`, `os`, `shutil`)

---

## Getting Started

**1. Clone the repository**
```bash
git clone https://github.com/your-username/student-data-system.git
cd student-data-system
```

**2. Run the system**
```bash
python main.py
```

That's it. No installs, no setup.

---

## Pipeline Steps

When you run `main.py`, it executes 7 steps automatically:

| Step | What Happens |
|------|-------------|
| 1 | Load `students.csv` and `tasks.json`, validate every record |
| 2 | Enrich records — compute average marks, grade, pass/fail, attendance status |
| 3 | Filter by grade / status / attendance and search by name |
| 4 | Update a student's marks and recompute their grade |
| 5 | Save processed data and reports to `output/` |
| 6 | Convert CSV → JSON and JSON → CSV |
| 7 | Back up source files with timestamps to `data/backups/` |

---

## Sample Data

**students.csv** — 10 student records with fields:
`student_id`, `name`, `age`, `grade`, `attendance`, `math`, `science`, `english`

**tasks.json** — 8 task records with fields:
`task_id`, `student_id`, `title`, `status`, `due_date`, `score`

---

## Output Files

After running, the `output/` folder contains:

| File | Description |
|------|-------------|
| `processed_students.csv / .json` | All students with computed fields |
| `grade_A_<timestamp>.csv / .json` | Grade A students only |
| `failing_<timestamp>.csv / .json` | Failing students only |
| `class_report.txt` | Human-readable class summary report |
| `class_report.json` | Machine-readable class summary report |
| `students_converted.json` | Result of CSV → JSON conversion |
| `tasks_converted.csv` | Result of JSON → CSV conversion |

---

## Modules

| Module | Responsibility |
|--------|---------------|
| `file_input.py` | Read CSV/JSON files, validate records |
| `processing.py` | Enrich, filter, search, summarise, update records |
| `automation.py` | Format conversion, report generation, file backups |
| `debugging.py` | Logging, input validation, safe execution, error reports |
| `output.py` | Save to CSV/JSON, print formatted tables and summaries |

---

## Tech Stack

| Component | Detail |
|-----------|--------|
| Language | Python 3.10+ |
| Libraries | Standard library only (`csv`, `json`, `logging`, `shutil`) |
| Editor | Visual Studio Code |

---

## License

This project is open source and available under the [MIT License](LICENSE).
