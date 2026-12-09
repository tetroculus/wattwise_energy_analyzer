"""Rule-based energy-saving tip generator."""

from .analysis import rank_appliances
from .metrics import DEFAULT_RATE, calculate_cost, calculate_kwh


def generate_tips(appliances, rate=DEFAULT_RATE):
    """Generate rule-based energy-saving tips tailored to current appliances."""
    if not appliances:
        return [
            "Add your household appliances first so WattWise can analyze "
            "your consumption and generate tailored energy-saving tips."
        ]

    effective_rate = DEFAULT_RATE if rate is None else float(rate)
    analysis = rank_appliances(appliances, effective_rate, period="monthly")
    ranked = analysis["ranked"]
    tips = []

    top = ranked[0]
    if top["monthly_kwh"] > 0:
        one_hour_saved_kwh = calculate_kwh(
            top["power_watts"], 1.0, top["days_per_month"]
        )
        one_hour_saved_cost = calculate_cost(one_hour_saved_kwh, effective_rate)
        tips.append(
            f"Top consumer: {top['name']} accounts for "
            f"{top['share_percent']:.1f}% of your monthly usage "
            f"({top['monthly_kwh']:.2f} kWh / PHP {top['monthly_cost']:.2f}). "
            f"Cutting 1 hour per day saves {one_hour_saved_kwh:.2f} kWh "
            f"(PHP {one_hour_saved_cost:.2f}/month)."
        )

    for item in ranked:
        name_lower = item["name"].lower()
        watts = item["power_watts"]
        avg_hours = item["avg_daily_hours"]
        max_day_hours = max(item["daily_hours"]) if item["daily_hours"] else 0.0

        is_aircon = "aircon" in name_lower or "air conditioner" in name_lower
        is_fridge = (
            "refrigerator" in name_lower
            or "fridge" in name_lower
            or "freezer" in name_lower
            or "ref" in name_lower.split()
        )

        if is_aircon:
            tips.append(
                f"Aircon efficiency ({item['name']}): Set thermostat to 24-25 C, "
                "clean filters every 2-4 weeks, and pair with an electric fan to "
                "circulate cool air faster."
            )
            if avg_hours >= 6.0 and watts >= 900:
                tips.append(
                    f"High aircon usage ({item['name']}): Running a high-wattage "
                    "unit for 6+ hrs/day adds up quickly; consider using timer mode "
                    "or raising the thermostat by 1-2 C."
                )
        elif is_fridge:
            tips.append(
                f"Refrigerator care ({item['name']}): Check door gaskets for leaks, "
                "let hot food cool before storing, and keep rear/bottom coils clean."
            )
        elif watts >= 500:
            tips.append(
                f"High-wattage device ({item['name']}, {watts:.0f} W): "
                "Avoid leaving it on 'keep warm' or standby mode; unplug or "
                "switch off immediately after use."
            )
        elif avg_hours >= 8.0 or max_day_hours >= 10.0:
            tips.append(
                f"Long daily runtime ({item['name']}, avg {avg_hours:.1f} hrs/day): "
                "Use a built-in timer, sleep mode, or eco setting to trim "
                "unneeded operating hours."
            )

        weekday_avg = sum(item["daily_hours"][:5]) / 5.0
        weekend_avg = sum(item["daily_hours"][5:]) / 2.0
        if weekend_avg >= weekday_avg + 2.0 and weekend_avg > 0:
            tips.append(
                f"Weekend spike detected for {item['name']} "
                f"(avg {weekend_avg:.1f} hrs/day on Sat-Sun vs. "
                f"{weekday_avg:.1f} hrs/day Mon-Fri): Monitor weekend usage "
                "to prevent bill surprises."
            )

        if any(
            kw in name_lower
            for kw in ("laptop", "tv", "television", "desktop", "computer", "pc")
        ):
            tips.append(
                f"Standby & brightness tip for {item['name']}: Lower screen "
                "brightness and power off at the outlet strip instead of "
                "leaving it on standby."
            )

    if len(tips) <= 1:
        tips.append(
            "Group appliances on switched power strips and unplug chargers "
            "when not actively in use to eliminate phantom loads."
        )

    # Deduplicate while preserving order.
    seen = set()
    unique_tips = []
    for tip in tips:
        if tip not in seen:
            seen.add(tip)
            unique_tips.append(tip)
    return unique_tips
