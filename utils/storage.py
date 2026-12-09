"""JSON persistence helpers for WattWise appliance records."""

import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DATA_PATH = os.path.join(BASE_DIR, "data", "appliances.json")


def _ensure_parent_dir(filepath):
    """Create the parent directory for filepath if it does not exist."""
    parent = os.path.dirname(os.path.abspath(filepath))
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)


def load_appliances(filepath=DEFAULT_DATA_PATH):
    """Load appliance records from a JSON file.

    Returns an empty list if the file is missing, empty, or invalid JSON.
    """
    if not os.path.exists(filepath):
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


def save_appliances(appliances, filepath=DEFAULT_DATA_PATH):
    """Save the list of appliance records to a JSON file."""
    _ensure_parent_dir(filepath)
    with open(filepath, "w", encoding="utf-8") as handle:
        json.dump(appliances, handle, indent=2)
        handle.write("\n")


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
):
    """Create a new appliance record, persist it to JSON, and return it."""
    appliances = load_appliances(filepath)
    record = {
        "id": get_next_id(appliances),
        "name": str(name).strip(),
        "power_watts": round(float(power_watts), 2),
        "daily_hours": [round(float(hour), 2) for hour in daily_hours],
        "days_per_month": int(days_per_month),
    }

    appliances.append(record)
    save_appliances(appliances, filepath)
    return record


def update_appliance(
    appliance_id,
    name=None,
    power_watts=None,
    daily_hours=None,
    days_per_month=None,
    filepath=DEFAULT_DATA_PATH,
):
    """Update an existing appliance record by ID and persist changes.

    Returns the updated record, or None if the ID was not found.
    """
    appliances = load_appliances(filepath)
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

    save_appliances(appliances, filepath)
    return target


def delete_appliance(appliance_id, filepath=DEFAULT_DATA_PATH):
    """Delete an appliance record by ID and persist changes.

    Returns True if a record was removed, False otherwise.
    """
    appliances = load_appliances(filepath)
    remaining = [item for item in appliances if item.get("id") != appliance_id]
    if len(remaining) == len(appliances):
        return False

    save_appliances(remaining, filepath)
    return True
