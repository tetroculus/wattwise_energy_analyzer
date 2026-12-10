"""JSON and CSV persistence helpers for WattWise appliance records."""

import csv
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DATA_PATH = os.path.join(BASE_DIR, "data", "appliances.json")
DEFAULT_CSV_PATH = os.path.join(BASE_DIR, "data", "appliances.csv")

DAY_HOUR_COLUMNS = (
    "mon_hours",
    "tue_hours",
    "wed_hours",
    "thu_hours",
    "fri_hours",
    "sat_hours",
    "sun_hours",
)

CSV_FIELDNAMES = (
    "id",
    "name",
    "power_watts",
    *DAY_HOUR_COLUMNS,
    "days_per_month",
)


def _ensure_parent_dir(filepath):
    """Create the parent directory for filepath if it does not exist."""
    parent = os.path.dirname(os.path.abspath(filepath))
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)


def _resolve_csv_path(filepath, csv_filepath=None):
    """Return the CSV path corresponding to filepath unless explicitly provided."""
    if csv_filepath is not None:
        return csv_filepath
    if os.path.abspath(filepath) == os.path.abspath(DEFAULT_DATA_PATH):
        return DEFAULT_CSV_PATH
    stem, ext = os.path.splitext(filepath)
    if ext.lower() == ".csv":
        return filepath
    return f"{stem}.csv"


def _appliance_to_csv_row(item):
    """Convert an appliance record dictionary to a flat CSV row dictionary."""
    raw_hours = item.get("daily_hours", [])
    hours = [
        round(float(raw_hours[idx]), 2) if idx < len(raw_hours) else 0.0
        for idx in range(7)
    ]
    item_id = item.get("id")
    days = item.get("days_per_month")
    row = {
        "id": int(item_id) if item_id is not None and item_id != "" else "",
        "name": str(item.get("name", "")).strip(),
        "power_watts": round(float(item.get("power_watts", 0.0)), 2),
        "days_per_month": int(days) if days is not None and days != "" else "",
    }
    for col, hour in zip(DAY_HOUR_COLUMNS, hours):
        row[col] = hour
    return row


def _csv_row_to_appliance(row):
    """Parse a CSV row dictionary back into an appliance record dictionary."""
    if any(row.get(col) is None for col in CSV_FIELDNAMES):
        raise ValueError("Incomplete CSV row.")
    name = str(row["name"]).strip()
    if not name:
        raise ValueError("Blank appliance name.")
    return {
        "id": int(str(row["id"]).strip()),
        "name": name,
        "power_watts": round(float(str(row["power_watts"]).strip()), 2),
        "daily_hours": [
            round(float(str(row[col]).strip()), 2) for col in DAY_HOUR_COLUMNS
        ],
        "days_per_month": int(str(row["days_per_month"]).strip()),
    }


def load_appliances_csv(filepath=DEFAULT_CSV_PATH):
    """Load appliance records from a CSV file.

    Returns an empty list if the file is missing, empty, or invalid CSV.
    """
    if not os.path.exists(filepath):
        return []

    try:
        with open(filepath, "r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames or any(
                col not in reader.fieldnames for col in CSV_FIELDNAMES
            ):
                return []

            records = []
            for row in reader:
                if not any(
                    val is not None and str(val).strip() for val in row.values()
                ):
                    continue
                try:
                    records.append(_csv_row_to_appliance(row))
                except (ValueError, KeyError, TypeError):
                    continue
            return records
    except (OSError, csv.Error):
        return []


def save_appliances_csv(appliances, filepath=DEFAULT_CSV_PATH):
    """Save the list of appliance records to a CSV file."""
    _ensure_parent_dir(filepath)
    with open(filepath, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        for item in appliances:
            if isinstance(item, dict):
                writer.writerow(_appliance_to_csv_row(item))


def load_appliances(filepath=DEFAULT_DATA_PATH, csv_filepath=None):
    """Load appliance records from JSON, falling back to CSV if JSON is absent.

    Returns an empty list if both files are missing, empty, or invalid.
    """
    if os.path.splitext(filepath)[1].lower() == ".csv":
        return load_appliances_csv(filepath)

    if not os.path.exists(filepath):
        resolved_csv = _resolve_csv_path(filepath, csv_filepath)
        if os.path.exists(resolved_csv):
            return load_appliances_csv(resolved_csv)
        return []

    try:
        with open(filepath, "r", encoding="utf-8") as handle:
            content = handle.read().strip()
            if not content:
                return []
            data = json.loads(content)
            if isinstance(data, list):
                return [item for item in data if isinstance(item, dict)]
            return []
    except (OSError, ValueError):
        return []


def save_appliances(appliances, filepath=DEFAULT_DATA_PATH, csv_filepath=None):
    """Save the list of appliance records to both JSON and CSV files."""
    _ensure_parent_dir(filepath)
    with open(filepath, "w", encoding="utf-8") as handle:
        json.dump(appliances, handle, indent=2)
        handle.write("\n")

    resolved_csv = _resolve_csv_path(filepath, csv_filepath)
    save_appliances_csv(appliances, resolved_csv)


def get_next_id(appliances):
    """Return the next available integer ID based on existing records."""
    highest = 0
    for item in appliances:
        item_id = item.get("id", 0)
        if isinstance(item_id, int) and not isinstance(item_id, bool) and item_id > highest:
            highest = item_id
    return highest + 1


def find_appliance_by_id(appliances, appliance_id):
    """Return the appliance dictionary matching appliance_id, or None."""
    for item in appliances:
        if item.get("id") == appliance_id:
            return item
    return None


def add_appliance(
    name,
    power_watts,
    daily_hours,
    days_per_month,
    filepath=DEFAULT_DATA_PATH,
    csv_filepath=None,
):
    """Create a new appliance record, persist to JSON and CSV, and return it."""
    appliances = load_appliances(filepath, csv_filepath=csv_filepath)
    record = {
        "id": get_next_id(appliances),
        "name": str(name).strip(),
        "power_watts": round(float(power_watts), 2),
        "daily_hours": [round(float(hour), 2) for hour in daily_hours],
        "days_per_month": int(days_per_month),
    }

    appliances.append(record)
    save_appliances(appliances, filepath, csv_filepath=csv_filepath)
    return record


def update_appliance(
    appliance_id,
    name=None,
    power_watts=None,
    daily_hours=None,
    days_per_month=None,
    filepath=DEFAULT_DATA_PATH,
    csv_filepath=None,
):
    """Update an existing appliance record by ID and persist changes.

    Returns the updated record, or None if the ID was not found.
    """
    appliances = load_appliances(filepath, csv_filepath=csv_filepath)
    target = find_appliance_by_id(appliances, appliance_id)
    if target is None:
        return None

    if name is not None:
        target["name"] = str(name).strip()
    if power_watts is not None:
        target["power_watts"] = round(float(power_watts), 2)
    if daily_hours is not None:
        target["daily_hours"] = [round(float(hour), 2) for hour in daily_hours]
    if days_per_month is not None:
        target["days_per_month"] = int(days_per_month)

    save_appliances(appliances, filepath, csv_filepath=csv_filepath)
    return target


def delete_appliance(appliance_id, filepath=DEFAULT_DATA_PATH, csv_filepath=None):
    """Delete an appliance record by ID and persist changes.

    Returns True if a record was removed, False otherwise.
    """
    appliances = load_appliances(filepath, csv_filepath=csv_filepath)
    remaining = [item for item in appliances if item.get("id") != appliance_id]
    if len(remaining) == len(appliances):
        return False

    save_appliances(remaining, filepath, csv_filepath=csv_filepath)
    return True
