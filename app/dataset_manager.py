import re
from pathlib import Path

from .config import (
    ALLOWED_IMAGE_SUFFIXES,
    DATASET_DIR,
    EMPLOYEE_CODE_DIGITS,
    EMPLOYEE_CODE_PREFIX,
)
from .data_store import (
    prune_face_images,
    prune_users_without_face_images,
    replace_face_images,
    upsert_user,
)

EMPLOYEE_FILE_PATTERN = re.compile(
    rf"^({EMPLOYEE_CODE_PREFIX}\d{{{EMPLOYEE_CODE_DIGITS}}})(?:[_\-\s](.+))?$",
    re.IGNORECASE,
)


def _display_name_from_stem(raw_name: str, employee_code: str) -> str:
    if not raw_name:
        return employee_code
    cleaned = raw_name.replace("_", " ").replace("-", " ").strip()
    return cleaned or employee_code


def parse_employee_file(image_path: Path):
    match = EMPLOYEE_FILE_PATTERN.match(image_path.stem)
    if not match:
        return None

    employee_code = match.group(1).upper()
    employee_name = _display_name_from_stem(match.group(2) or "", employee_code)
    return {
        "user_id": employee_code,
        "name": employee_name,
        "image_path": str(image_path.resolve()),
    }


def scan_dataset():
    DATASET_DIR.mkdir(parents=True, exist_ok=True)

    employees = {}
    invalid_files = []
    duplicate_codes = []

    for image_path in sorted(DATASET_DIR.iterdir()):
        if not image_path.is_file():
            continue

        if image_path.name.startswith("."):
            continue

        if image_path.suffix.lower() not in ALLOWED_IMAGE_SUFFIXES:
            invalid_files.append(
                {
                    "file": image_path.name,
                    "reason": "unsupported_extension",
                }
            )
            continue

        parsed = parse_employee_file(image_path)
        if parsed is None:
            invalid_files.append(
                {
                    "file": image_path.name,
                    "reason": "invalid_employee_code_format",
                }
            )
            continue

        user_id = parsed["user_id"]
        if user_id in employees:
            duplicate_codes.append(user_id)
            continue

        employees[user_id] = parsed

    return {
        "dataset_dir": str(DATASET_DIR),
        "employees": list(employees.values()),
        "invalid_files": invalid_files,
        "duplicate_codes": sorted(set(duplicate_codes)),
    }


def sync_dataset_to_database():
    report = scan_dataset()
    valid_paths = []

    for employee in report["employees"]:
        upsert_user(employee["user_id"], employee["name"])
        replace_face_images(employee["user_id"], [employee["image_path"]])
        valid_paths.append(employee["image_path"])

    prune_face_images(valid_paths)
    prune_users_without_face_images()

    report["synced_users"] = len(report["employees"])
    report["valid_images"] = len(valid_paths)
    return report
