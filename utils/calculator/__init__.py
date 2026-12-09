"""Calculator subpackage exporting validation, metrics, analysis, simulation, and tips."""

from . import analysis, metrics, simulator, tips, validators
from .analysis import filter_appliances, rank_appliances
from .metrics import (
    DEFAULT_RATE,
    calculate_appliance_metrics,
    calculate_cost,
    calculate_kwh,
    calculate_summary,
)
from .simulator import simulate_what_if
from .tips import generate_tips
from .validators import (
    DAYS_OF_WEEK,
    validate_appliance_data,
    validate_daily_hours,
    validate_days_per_month,
    validate_name,
    validate_power_watts,
    validate_rate,
    validate_single_hour,
)

__all__ = [
    "DAYS_OF_WEEK",
    "DEFAULT_RATE",
    "analysis",
    "calculate_appliance_metrics",
    "calculate_cost",
    "calculate_kwh",
    "calculate_summary",
    "filter_appliances",
    "generate_tips",
    "metrics",
    "rank_appliances",
    "simulate_what_if",
    "simulator",
    "tips",
    "validate_appliance_data",
    "validate_daily_hours",
    "validate_days_per_month",
    "validate_name",
    "validate_power_watts",
    "validate_rate",
    "validate_single_hour",
    "validators",
]
