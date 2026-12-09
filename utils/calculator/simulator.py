"""What-If operating schedule simulator."""

from .metrics import DEFAULT_RATE, calculate_appliance_metrics


def simulate_what_if(
    appliance,
    proposed_daily_hours,
    rate=DEFAULT_RATE,
    proposed_days_per_month=None,
):
    """Compare original vs. proposed monthly kWh and PHP cost for an appliance."""
    effective_rate = DEFAULT_RATE if rate is None else float(rate)
    original = calculate_appliance_metrics(appliance, effective_rate)
    new_days = (
        int(proposed_days_per_month)
        if proposed_days_per_month is not None
        else int(appliance["days_per_month"])
    )

    proposed_record = {
        "id": appliance["id"],
        "name": appliance["name"],
        "power_watts": appliance["power_watts"],
        "daily_hours": list(proposed_daily_hours),
        "days_per_month": new_days,
    }
    proposed = calculate_appliance_metrics(proposed_record, effective_rate)

    kwh_saved = original["monthly_kwh"] - proposed["monthly_kwh"]
    cost_saved = original["monthly_cost"] - proposed["monthly_cost"]
    percent_change = (
        ((proposed["monthly_kwh"] - original["monthly_kwh"]) / original["monthly_kwh"])
        * 100.0
        if original["monthly_kwh"] > 0
        else 0.0
    )

    return {
        "appliance": appliance,
        "rate": effective_rate,
        "original": original,
        "proposed": proposed,
        "kwh_saved": kwh_saved,
        "cost_saved": cost_saved,
        "percent_change": percent_change,
    }
