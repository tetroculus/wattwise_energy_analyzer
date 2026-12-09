"""Input validation helpers for WattWise appliance and rate fields."""

import math

DAYS_OF_WEEK = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def _parse_float(value):
    """Convert value to finite float if numeric (excluding bool), else None."""
    if isinstance(value, bool):
        return None
    try:
        num = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(num):
        return None
    return num


def validate_name(name):
    """Validate that an appliance name is non-blank."""
    if not isinstance(name, str) or not name.strip():
        return False, "", "Appliance name cannot be blank."
    return True, name.strip(), ""


def validate_power_watts(value):
    """Validate that wattage is a number strictly greater than 0."""
    watts = _parse_float(value)
    if watts is None or watts <= 0:
        return False, 0.0, "Power wattage must be a number greater than 0."
    return True, watts, ""


def validate_single_hour(value):
    """Validate a single day's operating hours within 0 to 24 inclusive."""
    hours = _parse_float(value)
    if hours is None or hours < 0 or hours > 24:
        return False, 0.0, "Daily hours must be between 0 and 24."
    return True, hours, ""


def validate_daily_hours(daily_hours):
    """Validate a 7-element Mon-Sun sequence of daily hours (each 0-24)."""
    if not isinstance(daily_hours, (list, tuple)) or len(daily_hours) != 7:
        return (
            False,
            [],
            "Daily hours must be a 7-day list for Mon through Sun.",
        )

    cleaned = []
    for index, raw_hour in enumerate(daily_hours):
        valid, hour, err = validate_single_hour(raw_hour)
        if not valid:
            return False, [], f"{DAYS_OF_WEEK[index]}: {err}"
        cleaned.append(hour)
    return True, cleaned, ""


def validate_days_per_month(value):
    """Validate that days per month is an integer from 1 to 31 inclusive."""
    if isinstance(value, bool):
        return False, 0, "Days per month must be a whole number from 1 to 31."

    try:
        if isinstance(value, float) and not value.is_integer():
            return (
                False,
                0,
                "Days per month must be a whole number from 1 to 31.",
            )
        if isinstance(value, str):
            stripped = value.strip()
            if not stripped or not stripped.lstrip("+-").isdigit():
                return (
                    False,
                    0,
                    "Days per month must be a whole number from 1 to 31.",
                )
            days = int(stripped)
        else:
            days = int(value)
    except (TypeError, ValueError):
        return False, 0, "Days per month must be a whole number from 1 to 31."

    if days < 1 or days > 31:
        return False, 0, "Days per month must be between 1 and 31."
    return True, days, ""


def validate_rate(value):
    """Validate that the electricity rate (PHP/kWh) is greater than 0."""
    rate = _parse_float(value)
    if rate is None or rate <= 0:
        return False, 0.0, "Electricity rate must be a number greater than 0."
    return True, rate, ""


def validate_appliance_data(name, power_watts, daily_hours, days_per_month):
    """Validate all fields of an appliance record."""
    ok, clean_name, err = validate_name(name)
    if not ok:
        return False, None, err

    ok, clean_watts, err = validate_power_watts(power_watts)
    if not ok:
        return False, None, err

    ok, clean_hours, err = validate_daily_hours(daily_hours)
    if not ok:
        return False, None, err

    ok, clean_days, err = validate_days_per_month(days_per_month)
    if not ok:
        return False, None, err

    return (
        True,
        {
            "name": clean_name,
            "power_watts": clean_watts,
            "daily_hours": clean_hours,
            "days_per_month": clean_days,
        },
        "",
    )
