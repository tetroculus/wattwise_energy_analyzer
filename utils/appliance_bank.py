"""Standard wattage presets for common household appliances."""

APPLIANCE_BANK = [
    {"name": "Air Conditioner", "standard_watts": 1000},
    {"name": "Electric Fan", "standard_watts": 60},
    {"name": "Refrigerator", "standard_watts": 150},
    {"name": "Television", "standard_watts": 100},
    {"name": "Rice Cooker", "standard_watts": 650},
    {"name": "Washing Machine", "standard_watts": 400},
    {"name": "Electric Kettle", "standard_watts": 1500},
    {"name": "Microwave Oven", "standard_watts": 1000},
    {"name": "Induction Cooker", "standard_watts": 1200},
    {"name": "Laptop / Computer", "standard_watts": 100},
    {"name": "Electric Iron", "standard_watts": 1000},
    {"name": "Water Dispenser", "standard_watts": 500},
    {"name": "LED Light Bulb", "standard_watts": 10},
]


def get_appliances():
    """Return the list of regular appliance presets."""
    return list(APPLIANCE_BANK)
