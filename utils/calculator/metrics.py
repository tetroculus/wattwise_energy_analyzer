"""Core energy (kWh) and cost (PHP) metric calculations."""

DEFAULT_RATE = 12.0


def calculate_kwh(power_watts, hours, days=1):
    """Compute energy consumption in kWh using E = (P * h * d) / 1000."""
    return (float(power_watts) * float(hours) * float(days)) / 1000.0


def calculate_cost(kwh, rate=DEFAULT_RATE):
    """Compute electricity cost in PHP using Cost = E * R."""
    effective_rate = DEFAULT_RATE if rate is None else float(rate)
    return float(kwh) * effective_rate


def calculate_appliance_metrics(appliance, rate=DEFAULT_RATE):
    """Compute daily, weekly, and monthly kWh and PHP cost for one appliance."""
    watts = float(appliance["power_watts"])
    daily_hours = [float(h) for h in appliance["daily_hours"]]
    days_per_month = int(appliance["days_per_month"])

    weekly_hours = sum(daily_hours)
    avg_daily_hours = weekly_hours / 7.0

    mon_sun_kwh = [calculate_kwh(watts, h, 1) for h in daily_hours]
    daily_kwh = calculate_kwh(watts, avg_daily_hours, 1)
    weekly_kwh = sum(mon_sun_kwh)
    monthly_kwh = calculate_kwh(watts, avg_daily_hours, days_per_month)

    return {
        "id": appliance["id"],
        "name": appliance["name"],
        "power_watts": watts,
        "daily_hours": daily_hours,
        "days_per_month": days_per_month,
        "avg_daily_hours": avg_daily_hours,
        "weekly_hours": weekly_hours,
        "mon_sun_kwh": mon_sun_kwh,
        "daily_kwh": daily_kwh,
        "daily_cost": calculate_cost(daily_kwh, rate),
        "weekly_kwh": weekly_kwh,
        "weekly_cost": calculate_cost(weekly_kwh, rate),
        "monthly_kwh": monthly_kwh,
        "monthly_cost": calculate_cost(monthly_kwh, rate),
    }


def calculate_summary(appliances, rate=DEFAULT_RATE):
    """Compute per-appliance metrics and overall daily/weekly/monthly totals."""
    effective_rate = DEFAULT_RATE if rate is None else float(rate)
    items = [calculate_appliance_metrics(app, effective_rate) for app in appliances]
    total_daily_kwh = sum(item["daily_kwh"] for item in items)
    total_weekly_kwh = sum(item["weekly_kwh"] for item in items)
    total_monthly_kwh = sum(item["monthly_kwh"] for item in items)

    return {
        "rate": effective_rate,
        "items": items,
        "total_daily_kwh": total_daily_kwh,
        "total_daily_cost": calculate_cost(total_daily_kwh, effective_rate),
        "total_weekly_kwh": total_weekly_kwh,
        "total_weekly_cost": calculate_cost(total_weekly_kwh, effective_rate),
        "total_monthly_kwh": total_monthly_kwh,
        "total_monthly_cost": calculate_cost(total_monthly_kwh, effective_rate),
    }
