"""
Debugging Module
----------------
Centralised error handling, input validation, and logging utilities.
Wraps common failure points so the rest of the system gets clean,
informative error messages instead of raw tracebacks.
"""

import logging
import os
import traceback
from datetime import datetime
from functools import wraps


# ---------------------------------------------------------------------------
# Logger setup
# ---------------------------------------------------------------------------

LOG_DIR  = os.path.join(os.path.dirname(__file__), "..", "logs")
LOG_FILE = os.path.join(LOG_DIR, "system.log")


def get_logger(name: str = "student_system") -> logging.Logger:
    """
    Return a configured logger that writes to both the console and a log file.

    Args:
        name: Logger name (usually the calling module's __name__).

    Returns:
        Configured logging.Logger instance.
    """
    os.makedirs(LOG_DIR, exist_ok=True)

    logger = logging.getLogger(name)
    if logger.handlers:          # avoid adding duplicate handlers
        return logger

    logger.setLevel(logging.DEBUG)

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler — INFO and above
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    # File handler — DEBUG and above
    fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    return logger


# ---------------------------------------------------------------------------
# Decorator: safe execution wrapper
# ---------------------------------------------------------------------------

def safe_run(default=None, reraise: bool = False):
    """
    Decorator that catches any exception raised by the wrapped function,
    logs it, and returns `default` instead of crashing the program.

    Args:
        default : Value to return when an exception is caught.
        reraise : If True, re-raise the exception after logging.

    Usage:
        @safe_run(default=[])
        def risky_function():
            ...
    """
    def decorator(func):
        logger = get_logger(func.__module__)

        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as exc:
                logger.error(
                    "Exception in '%s': %s\n%s",
                    func.__qualname__,
                    exc,
                    traceback.format_exc(),
                )
                if reraise:
                    raise
                return default

        return wrapper
    return decorator


# ---------------------------------------------------------------------------
# Input validators
# ---------------------------------------------------------------------------

def validate_file_path(path: str, expected_ext: str | None = None) -> None:
    """
    Raise a descriptive error if a file path is invalid.

    Args:
        path        : File path to check.
        expected_ext: Optional extension check, e.g. '.csv'.

    Raises:
        TypeError          : path is not a string.
        ValueError         : path is empty or has wrong extension.
        FileNotFoundError  : file does not exist.
    """
    if not isinstance(path, str):
        raise TypeError(f"File path must be a string, got {type(path).__name__}.")
    if not path.strip():
        raise ValueError("File path must not be empty.")
    if expected_ext and not path.lower().endswith(expected_ext.lower()):
        raise ValueError(
            f"Expected a '{expected_ext}' file, got: '{path}'"
        )
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: '{path}'")


def validate_student_id(student_id: str, records: list[dict]) -> None:
    """
    Raise ValueError if student_id is not present in records.

    Args:
        student_id: ID to look up.
        records   : List of student record dicts.

    Raises:
        ValueError: If the ID is not found.
    """
    ids = [r.get("student_id") for r in records]
    if student_id not in ids:
        raise ValueError(
            f"Student ID '{student_id}' not found. "
            f"Available IDs: {ids}"
        )


def validate_score(value: float, field_name: str = "score") -> None:
    """
    Raise ValueError if a score is outside the 0–100 range.

    Args:
        value     : Numeric score to validate.
        field_name: Name used in the error message.

    Raises:
        ValueError: If value is not in [0, 100].
    """
    if not (0 <= value <= 100):
        raise ValueError(
            f"'{field_name}' must be between 0 and 100, got {value}."
        )


# ---------------------------------------------------------------------------
# Error report writer
# ---------------------------------------------------------------------------

def write_error_report(errors: list[str], output_path: str) -> None:
    """
    Persist a list of error messages to a plain-text file.

    Args:
        errors     : List of error strings.
        output_path: Destination file path.
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"Error Report — {timestamp}\n")
        f.write("=" * 50 + "\n")
        for i, err in enumerate(errors, start=1):
            f.write(f"{i:>3}. {err}\n")

    logger = get_logger()
    logger.info("Error report written to '%s' (%d errors)", output_path, len(errors))
