# WattWise - Household Energy Analyzer (CLI)

WattWise is a pure Python Command-Line Interface (CLI) application built with Python's standard library (`json`, `csv`, `os`) to estimate, analyze, and visualize household appliance electricity consumption and cost in PHP.

## Features

- **Regular Appliances & Standard Wattages (`utils/appliance_bank.py`)**: Simple selection of common household appliances (Air Conditioner, Electric Fan, Refrigerator, Television, Rice Cooker, Washing Machine, and more) with their standard power rates, the option to use the standard rate or customize the wattage, plus a custom appliance option.
- **JSON & CSV Persistence (`data/appliances.json`, `data/appliances.csv`)**: Stores appliance ID, name, wattage (`W`), 7-day Mon-Sun operating hours, and monthly usage days (`1-31`) in both JSON and CSV formats.
- **Input Validation**: Safely rejects blank names, non-positive wattage, daily hours outside `0-24`, and monthly days outside `1-31` without crashing.
- **Energy & Cost Calculations**: Computes daily, weekly, and monthly energy (`E = (P * h * d) / 1000` kWh) and electricity cost (`Cost = E * R` PHP, default `12.0` PHP/kWh).
- **Analyzer & Filtering**: Ranks appliances highest-to-lowest by kWh consumption, calculates percentage share of total usage, and filters specific appliances by ID or name keyword.
- **What-If Simulator & Tips**: Simulates adjusted daily operating hours to estimate monthly kWh/PHP savings and displays rule-based energy-saving tips tailored to appliance types.
- **Windows-Safe ASCII Visuals**: Plain ASCII tables and horizontal `#` bar charts for overall share and per-appliance Mon-Sun usage profiles.

## Project Structure

```text
wattwise_energy_analyzer/
|-- .gitignore
|-- README.md
|-- main.py
|-- data/
|   |-- appliances.json
|   |-- appliances.csv
|-- utils/
    |-- __init__.py
    |-- appliance_bank.py
    |-- storage.py
    |-- display.py
    |-- calculator/
        |-- __init__.py
        |-- validators.py
        |-- metrics.py
        |-- analysis.py
        |-- simulator.py
        |-- tips.py
```

## How to Run

Make sure you have Python 3 installed, then run directly from the project root:

```bash
python main.py
```
