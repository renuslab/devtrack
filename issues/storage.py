import json
from pathlib import Path

from django.conf import settings


# Define the data directory
DATA_DIR = Path(settings.BASE_DIR) / "data"

# Define JSON file paths
REPORTERS_FILE = DATA_DIR / "reporters.json"
ISSUES_FILE = DATA_DIR / "issues.json"


def _read_json(file_path):
    """
    Read records from a JSON file.
    Return an empty list if the file doesn't exist.
    """

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not file_path.exists():
        _write_json(file_path, [])
        return []

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON format in {file_path.name}"
        ) from error

    if not isinstance(data, list):
        raise ValueError(
            f"{file_path.name} must contain a JSON array"
        )

    return data


def _write_json(file_path, records):
    """
    Write records into a JSON file.
    """

    if not isinstance(records, list):
        raise TypeError("Records must be a list")

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=4, ensure_ascii=False)


# Reporter storage functions

def load_reporters():
    return _read_json(REPORTERS_FILE)


def save_reporters(reporters):
    _write_json(REPORTERS_FILE, reporters)


# Issue storage functions

def load_issues():
    return _read_json(ISSUES_FILE)


def save_issues(issues):
    _write_json(ISSUES_FILE, issues)