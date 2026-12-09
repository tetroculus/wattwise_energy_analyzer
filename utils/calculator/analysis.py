"""Appliance ranking and filtering helpers."""

from .metrics import DEFAULT_RATE, calculate_cost, calculate_summary


def rank_appliances(appliances, rate=DEFAULT_RATE, period="monthly"):
    """Rank appliances highest-to-lowest by kWh and attach percentage shares.

    period must be one of 'daily', 'weekly', or 'monthly'.
    """
    period_norm = str(period).strip().lower() if period is not None else "monthly"
    if period_norm not in ("daily", "weekly", "monthly"):
        period_norm = "monthly"
    kwh_key = f"{period_norm}_kwh"

    effective_rate = DEFAULT_RATE if rate is None else float(rate)
    summary = calculate_summary(appliances, effective_rate)
    items = summary["items"]
    total_kwh = sum(item[kwh_key] for item in items)

    sorted_items = sorted(items, key=lambda item: item[kwh_key], reverse=True)
    ranked = []
    for index, item in enumerate(sorted_items, start=1):
        share = (item[kwh_key] / total_kwh * 100.0) if total_kwh > 0 else 0.0
        entry = dict(item)
        entry["rank"] = index
        entry["share_percent"] = share
        ranked.append(entry)

    return {
        "period": period_norm,
        "rate": effective_rate,
        "total_kwh": total_kwh,
        "total_cost": calculate_cost(total_kwh, effective_rate),
        "ranked": ranked,
    }


def filter_appliances(appliances, appliance_ids=None, query=None):
    """Filter appliances by a collection of IDs and/or a name substring."""
    results = list(appliances)

    if appliance_ids is not None:
        allowed_ids = set(appliance_ids)
        results = [item for item in results if item.get("id") in allowed_ids]

    if query is not None and str(query).strip():
        needle = str(query).strip().lower()
        results = [
            item
            for item in results
            if needle in str(item.get("name", "")).lower()
        ]

    return results
