"""WattWise: Pure Python CLI household electricity analyzer and cost estimator."""

from utils import *


def _prompt_text(prompt_msg):
    """Safely read user input, stripping surrounding whitespace."""
    try:
        return input(prompt_msg).strip()
    except (EOFError, KeyboardInterrupt):
        print("\nInput cancelled.")
        return None


def _prompt_validated(prompt_msg, validator, allow_blank=False, default=None):
    """Prompt repeatedly until validator passes or user cancels."""
    while True:
        raw = _prompt_text(prompt_msg)
        if raw is None:
            return None
        if allow_blank and raw == "":
            return default
        ok, value, err = validator(raw)
        if ok:
            return value
        print(f"Error: {err}")


def _prompt_yes_no(prompt_msg):
    """Prompt repeatedly for y/yes or n/no; returns True/False or None on EOF."""
    while True:
        raw = _prompt_text(prompt_msg)
        if raw is None:
            return None
        lowered = raw.lower()
        if lowered in ("y", "yes"):
            return True
        if lowered in ("n", "no"):
            return False
        print("Error: Please enter 'y' or 'n'.")


def _prompt_int_id(prompt_msg, appliances):
    """Prompt for an existing appliance ID and return the matching record."""
    if not appliances:
        print("No appliances available.")
        return None

    while True:
        raw = _prompt_text(prompt_msg)
        if raw is None or raw == "":
            return None
        try:
            app_id = int(raw)
        except ValueError:
            print("Error: Please enter a valid numeric appliance ID.")
            continue

        record = storage.find_appliance_by_id(appliances, app_id)
        if record is None:
            print(f"Error: Appliance ID {app_id} was not found.")
            continue
        return record


def _prompt_daily_hours(existing=None):
    """Prompt for a 7-element Mon-Sun daily operating hours list."""
    while True:
        print("\nDaily operating hours (0-24 hrs):")
        print("  1. Same hours for all 7 days (Mon-Sun)")
        print("  2. Custom hours for each day (Mon through Sun)")
        print("  0. Cancel")
        if existing is not None:
            print("  (Press Enter to keep existing Mon-Sun hours)")

        choice = _prompt_text("Choose an option: ")
        if choice is None or choice == "0":
            return None
        if existing is not None and choice == "":
            return list(existing)

        if choice == "1":
            hours_val = _prompt_validated(
                "Enter daily hours (0-24): ",
                calculator.validators.validate_single_hour,
            )
            if hours_val is None:
                return None
            return [hours_val] * 7

        if choice == "2":
            hours = []
            for idx, day in enumerate(calculator.DAYS_OF_WEEK):
                default_hint = (
                    f" [current {existing[idx]:.1f}]" if existing else ""
                )
                val = _prompt_validated(
                    f"  {day} hours (0-24){default_hint}: ",
                    calculator.validators.validate_single_hour,
                    allow_blank=existing is not None,
                    default=existing[idx] if existing else None,
                )
                if val is None:
                    return None
                hours.append(val)
            return hours

        print("Invalid choice, try again.")


def _parse_id_list(raw_text):
    """Parse comma-separated integer IDs; returns list or None if invalid."""
    parts = [part.strip() for part in raw_text.split(",") if part.strip()]
    if not parts:
        return None
    ids = []
    for part in parts:
        try:
            ids.append(int(part))
        except ValueError:
            return None
    return ids


def choose(options, title, zero_label="Back"):
    """Display a numbered menu and return the 0-based index, or None on 0."""
    width = len(str(len(options)))
    print(f"\n=== {title} ===")
    for number, option in enumerate(options, start=1):
        print(f"  {number:>{width}}. {option}")
    print(f"  {'0':>{width}}. {zero_label}")

    while True:
        choice = _prompt_text("Choose an option: ")
        if choice is None or choice == "0":
            return None
        if choice.isascii() and choice.isdigit() and 1 <= int(choice) <= len(options):
            return int(choice) - 1
        print("Invalid choice, try again.")


def _prompt_power_rate_choice(preset):
    """Show standard wattage for a preset appliance and let user accept or customize."""
    std_watts = preset["standard_watts"]
    print(f"\nSelected: {preset['name']} (Standard power rate: {std_watts} W)")
    print(f"  1. Use standard power rate ({std_watts} W)")
    print("  2. Customize power rate (enter Watts)")
    print("  0. Back to Appliance List")

    while True:
        choice = _prompt_text("Choose an option: ")
        if choice is None:
            return None, False
        if choice == "0":
            return None, True
        if choice == "1":
            return float(std_watts), False
        if choice == "2":
            custom_watts = _prompt_validated(
                f"Enter custom power rating in Watts (standard {std_watts} W): ",
                calculator.validators.validate_power_watts,
            )
            return custom_watts, False
        print("Invalid choice, try again.")


def _prompt_appliance_choice():
    """Let the user choose a regular appliance or enter a custom one."""
    presets = appliance_bank.get_appliances()
    name_width = max(len(item["name"]) for item in presets)
    options = [
        f"{item['name'].ljust(name_width)}  (Standard: {item['standard_watts']} W)"
        for item in presets
    ] + ["Custom Appliance (Enter your own)"]

    while True:
        idx = choose(options, "Select Regular Appliance", zero_label="Cancel")
        if idx is None:
            return None

        if idx == len(presets):
            display.print_section("CUSTOM APPLIANCE ENTRY")
            name = _prompt_validated(
                "Appliance name (or '0' to go back): ",
                calculator.validators.validate_name,
            )
            if name is None:
                return None
            if name == "0":
                continue

            watts = _prompt_validated(
                "Power rating (Watts, > 0): ",
                calculator.validators.validate_power_watts,
            )
            if watts is None:
                return None
            return name, watts

        selected = presets[idx]
        watts, go_back = _prompt_power_rate_choice(selected)
        if go_back:
            continue
        if watts is None:
            return None

        label = _prompt_validated(
            f"Appliance label [{selected['name']}] (Enter to keep, or type custom): ",
            calculator.validators.validate_name,
            allow_blank=True,
            default=selected["name"],
        )
        if label is None:
            return None
        return label, watts


def action_dashboard(state):
    """Display the overall WattWise energy dashboard."""
    appliances = storage.load_appliances()
    display.display_dashboard(appliances, state["rate"])


def action_add_appliance(_state):
    """Prompt for appliance fields and save a new record."""
    selection = _prompt_appliance_choice()
    if selection is None:
        return False

    name, watts = selection

    daily_hours = _prompt_daily_hours()
    if daily_hours is None:
        return False

    days = _prompt_validated(
        "Days used per month (1-31): ",
        calculator.validators.validate_days_per_month,
    )
    if days is None:
        return False

    created = storage.add_appliance(name, watts, daily_hours, days)
    print(
        f"Added appliance #{created['id']}: {created['name']} "
        f"({created['power_watts']:.0f} W)."
    )
    return True


def action_view_appliance_bank(_state):
    """Display the regular appliances list and their standard wattages."""
    display.display_appliance_bank(appliance_bank.get_appliances())


def action_update_appliance(_state):
    """Prompt for an appliance ID and update its stored fields."""
    appliances = storage.load_appliances()
    target = _prompt_int_id(
        "Enter appliance ID to update (blank to cancel): ",
        appliances,
    )
    if target is None:
        return

    print(
        f"Updating #{target['id']} ({target['name']}). "
        "Leave blank to keep current value."
    )
    new_name = _prompt_validated(
        f"Name [{target['name']}]: ",
        calculator.validators.validate_name,
        allow_blank=True,
        default=target["name"],
    )
    if new_name is None:
        return

    new_watts = _prompt_validated(
        f"Watts [{target['power_watts']}]: ",
        calculator.validators.validate_power_watts,
        allow_blank=True,
        default=target["power_watts"],
    )
    if new_watts is None:
        return

    new_hours = _prompt_daily_hours(existing=target["daily_hours"])
    if new_hours is None:
        return

    new_days = _prompt_validated(
        f"Days/month [{target['days_per_month']}]: ",
        calculator.validators.validate_days_per_month,
        allow_blank=True,
        default=target["days_per_month"],
    )
    if new_days is None:
        return

    updated = storage.update_appliance(
        target["id"],
        name=new_name,
        power_watts=new_watts,
        daily_hours=new_hours,
        days_per_month=new_days,
    )
    if updated:
        print(f"Updated appliance #{updated['id']}: {updated['name']}.")


def action_delete_appliance(_state):
    """Prompt for an appliance ID, confirm, and delete the record."""
    appliances = storage.load_appliances()
    target = _prompt_int_id(
        "Enter appliance ID to delete (blank to cancel): ",
        appliances,
    )
    if target is None:
        return

    confirm = _prompt_text(
        f"Delete '{target['name']}' (ID {target['id']})? (y/n): "
    )
    if confirm and confirm.lower() in ("y", "yes"):
        if storage.delete_appliance(target["id"]):
            print(f"Deleted appliance #{target['id']}.")
        else:
            print("Error: Could not delete appliance.")
    else:
        print("Deletion cancelled.")


def action_inspect_chart(state):
    """Display the Mon-Sun usage chart for a chosen appliance."""
    appliances = storage.load_appliances()
    display.display_appliance_list(appliances)
    target = _prompt_int_id(
        "Enter appliance ID to inspect (blank to cancel): ",
        appliances,
    )
    if target is not None:
        metrics = calculator.metrics.calculate_appliance_metrics(
            target, state["rate"]
        )
        display.display_appliance_weekly_chart(metrics)


def action_rank_all(state):
    """Rank all stored appliances from highest to lowest monthly kWh."""
    appliances = storage.load_appliances()
    ranked = calculator.analysis.rank_appliances(
        appliances, state["rate"], period="monthly"
    )
    display.display_ranked_analysis(ranked)


def action_filter_by_ids(state):
    """Filter appliances by comma-separated IDs and display ranked analysis."""
    appliances = storage.load_appliances()
    display.display_appliance_list(appliances)
    raw_ids = _prompt_text("Enter comma-separated IDs (e.g., 1, 4): ")
    if raw_ids is None:
        return

    parsed_ids = _parse_id_list(raw_ids)
    if parsed_ids is None:
        print("Error: Please enter valid numeric IDs separated by commas.")
        return

    subset = calculator.analysis.filter_appliances(
        appliances, appliance_ids=parsed_ids
    )
    ranked = calculator.analysis.rank_appliances(
        subset, state["rate"], period="monthly"
    )
    display.display_ranked_analysis(
        ranked,
        title="FILTERED APPLIANCE ANALYSIS (BY ID)",
    )


def action_filter_by_name(state):
    """Filter appliances by name keyword and display ranked analysis."""
    appliances = storage.load_appliances()
    query = _prompt_text("Enter appliance name keyword: ")
    if query is None or not query.strip():
        print("Error: Search keyword cannot be blank.")
        return

    subset = calculator.analysis.filter_appliances(appliances, query=query)
    ranked = calculator.analysis.rank_appliances(
        subset, state["rate"], period="monthly"
    )
    display.display_ranked_analysis(
        ranked,
        title=f"FILTERED APPLIANCE ANALYSIS ('{query.strip()}')",
    )


def action_what_if(state):
    """Simulate proposed operating hours and days/month for one appliance."""
    appliances = storage.load_appliances()
    if not appliances:
        print("No appliances stored yet. Add appliances first.")
        return

    display.display_appliance_list(appliances)
    target = _prompt_int_id(
        "Select appliance ID to simulate (blank to cancel): ",
        appliances,
    )
    if target is None:
        return

    print(
        f"\nSimulating changes for: {target['name']} "
        f"({target['power_watts']:.0f} W)"
    )
    proposed_hours = _prompt_daily_hours(existing=target["daily_hours"])
    if proposed_hours is None:
        return

    proposed_days = _prompt_validated(
        f"Proposed days/month (1-31) [Enter to keep {target['days_per_month']}]: ",
        calculator.validators.validate_days_per_month,
        allow_blank=True,
        default=target["days_per_month"],
    )
    if proposed_days is None:
        return

    result = calculator.simulator.simulate_what_if(
        target,
        proposed_hours,
        rate=state["rate"],
        proposed_days_per_month=proposed_days,
    )
    display.display_what_if_result(result)


def action_view_tips(state):
    """Display rule-based energy-saving tips for current appliances."""
    appliances = storage.load_appliances()
    tips = calculator.tips.generate_tips(appliances, state["rate"])
    display.display_tips(tips)


def action_set_rate(state):
    """Configure the electricity rate (PHP/kWh) in session state."""
    display.print_section("ELECTRICITY RATE CONFIGURATION")
    current_rate = state["rate"]
    if current_rate is None:
        print("Current Rate: Not set")
        new_rate = _prompt_validated(
            "Enter electricity rate in PHP/kWh: ",
            calculator.validators.validate_rate,
        )
    else:
        print(f"Current Rate: PHP {current_rate:.2f} / kWh")
        new_rate = _prompt_validated(
            "Enter new rate in PHP/kWh (blank to keep current): ",
            calculator.validators.validate_rate,
            allow_blank=True,
            default=current_rate,
        )
    if new_rate is not None:
        state["rate"] = new_rate
        print(f"Electricity rate set to PHP {new_rate:.2f} / kWh.")


SUBMENUS = {
    "Manage Appliances": [
        ("Add Appliance", action_add_appliance),
        ("Update Appliance", action_update_appliance),
        ("Delete Appliance", action_delete_appliance),
        ("Inspect Appliance Mon-Sun Usage Chart", action_inspect_chart),
        ("View Regular Appliances (Standard Power Rates)", action_view_appliance_bank),
    ],
    "Analyzer & Filter": [
        ("Rank All Appliances (Highest to Lowest)", action_rank_all),
        ("Filter by Appliance IDs (e.g., 1,3)", action_filter_by_ids),
        ("Filter by Appliance Name", action_filter_by_name),
        ("View Mon-Sun Usage Chart for an Appliance", action_inspect_chart),
    ],
    "What-If Simulator & Tips": [
        ("Run What-If Operating Hours Simulation", action_what_if),
        ("View Rule-Based Energy-Saving Tips", action_view_tips),
    ],
}


def run_submenu(title, state, show_appliances=False, require_appliances=False):
    """Run a submenu loop driven by SUBMENUS[title]."""
    actions = SUBMENUS[title]
    labels = [label for label, _ in actions]

    while True:
        appliances = storage.load_appliances()
        if require_appliances and not appliances:
            print("\nNo appliances stored yet. Add appliances first.")
            return
        if show_appliances:
            print()
            display.display_appliance_list(appliances)

        idx = choose(labels, title, zero_label="Back")
        if idx is None:
            return

        _, handler = actions[idx]
        handler(state)


MAIN_MENU = [
    ("Dashboard", action_dashboard),
    (
        "Manage Appliances",
        lambda state: run_submenu(
            "Manage Appliances", state, show_appliances=True
        ),
    ),
    (
        "Analyzer & Filter",
        lambda state: run_submenu(
            "Analyzer & Filter", state, require_appliances=True
        ),
    ),
    (
        "What-If Simulator & Tips",
        lambda state: run_submenu("What-If Simulator & Tips", state),
    ),
    (
        lambda state: (
            f"Electricity Rate (Current: PHP {state['rate']:.2f}/kWh)"
            if state["rate"] is not None
            else "Electricity Rate (Not set)"
        ),
        action_set_rate,
    ),
]


def _prompt_initial_setup(state):
    """Prompt the user to configure rate and initial appliances on startup."""
    action_set_rate(state)
    if state["rate"] is None:
        return False

    while not storage.load_appliances():
        add_now = _prompt_yes_no(
            "\nNo appliances stored yet. Add an appliance now? (y/n): "
        )
        if not add_now:
            return True
        added = action_add_appliance(state)
        if not added:
            continue
        while True:
            add_more = _prompt_yes_no("\nAdd another appliance? (y/n): ")
            if not add_more:
                return True
            action_add_appliance(state)

    return True


def main():
    """Run the interactive WattWise CLI menu loop."""
    state = {"rate": None}
    display.print_header("WELCOME TO WATTWISE - HOUSEHOLD ENERGY ANALYZER")

    if not _prompt_initial_setup(state):
        print("Exiting WattWise. Goodbye!")
        return

    while True:
        labels = [
            label(state) if callable(label) else label
            for label, _ in MAIN_MENU
        ]
        idx = choose(labels, "WattWise Main Menu", zero_label="Quit")
        if idx is None:
            print("Exiting WattWise. Goodbye!")
            break

        _, handler = MAIN_MENU[idx]
        try:
            handler(state)
        except Exception as exc:
            print(f"An unexpected error occurred: {exc}")


if __name__ == "__main__":
    main()
