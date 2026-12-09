"""Plain ASCII tables and horizontal bar charts for Windows-safe CLI output."""

from utils.calculator import DAYS_OF_WEEK, calculate_summary, rank_appliances


def _format_table(headers, rows, alignments=None):
    """Build a standard ASCII bordered table from headers and string rows."""
    if alignments is None:
        alignments = ["<"] * len(headers)

    widths = [len(str(h)) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], len(str(cell)))

    border = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

    def format_row(values):
        cells = []
        for idx, val in enumerate(values):
            text = str(val)
            align = alignments[idx]
            if align == ">":
                cells.append(" " + text.rjust(widths[idx]) + " ")
            else:
                cells.append(" " + text.ljust(widths[idx]) + " ")
        return "|" + "|".join(cells) + "|"

    lines = [border, format_row(headers), border]
    for row in rows:
        lines.append(format_row(row))
    lines.append(border)
    return "\n".join(lines)


def _ascii_bar(value, max_value, width=30):
    """Return a horizontal '#' ASCII bar scaled relative to max_value."""
    if max_value <= 0 or value <= 0:
        return ""
    filled = int(round((value / max_value) * width))
    if filled == 0 and value > 0:
        filled = 1
    return "#" * min(filled, width)


def print_header(title):
    """Print a prominent ASCII banner header."""
    line = "=" * 72
    print(f"\n{line}")
    print(f"  {title}")
    print(line)


def print_section(title):
    """Print a section divider."""
    print(f"\n--- {title} ---")


def display_appliance_list(appliances):
    """Display stored appliances with ID, wattage, days/month, and Mon-Sun hrs."""
    if not appliances:
        print("\nNo appliances stored yet.")
        return

    headers = ["ID", "Name", "Watts", "Days/Mo", "Mon-Sun Hours"]
    alignments = [">", "<", ">", ">", "<"]
    rows = []
    for app in appliances:
        hours_str = " ".join(f"{float(h):.1f}" for h in app["daily_hours"])
        rows.append([
            app["id"],
            app["name"],
            f"{float(app['power_watts']):.1f}",
            app["days_per_month"],
            hours_str,
        ])
    print(_format_table(headers, rows, alignments))


def display_dashboard(appliances, rate):
    """Display overall totals, per-appliance breakdown table, and share bars."""
    print_header("WATTWISE HOUSEHOLD ENERGY DASHBOARD")
    summary = calculate_summary(appliances, rate)
    items = summary["items"]

    print(f"Appliances Tracked : {len(items)}")
    print(f"Electricity Rate   : PHP {summary['rate']:.2f} / kWh")

    if not items:
        print("\nNo appliances found. Add appliances from the Manage menu.")
        return

    print_section("OVERALL CONSUMPTION & COST SUMMARY")
    summary_headers = ["Period", "Total Energy (kWh)", "Total Cost (PHP)"]
    summary_rows = [
        [
            "Daily (Avg)",
            f"{summary['total_daily_kwh']:.3f}",
            f"PHP {summary['total_daily_cost']:.2f}",
        ],
        [
            "Weekly",
            f"{summary['total_weekly_kwh']:.3f}",
            f"PHP {summary['total_weekly_cost']:.2f}",
        ],
        [
            "Monthly",
            f"{summary['total_monthly_kwh']:.3f}",
            f"PHP {summary['total_monthly_cost']:.2f}",
        ],
    ]
    print(_format_table(summary_headers, summary_rows, ["<", ">", ">"]))

    print_section("APPLIANCE BREAKDOWN")
    headers = [
        "ID",
        "Appliance",
        "Watts",
        "Avg h/d",
        "Days",
        "Daily kWh",
        "Weekly kWh",
        "Monthly kWh",
        "Monthly PHP",
    ]
    alignments = [">", "<", ">", ">", ">", ">", ">", ">", ">"]
    rows = []
    for item in items:
        rows.append([
            item["id"],
            item["name"],
            f"{item['power_watts']:.0f}",
            f"{item['avg_daily_hours']:.2f}",
            item["days_per_month"],
            f"{item['daily_kwh']:.3f}",
            f"{item['weekly_kwh']:.2f}",
            f"{item['monthly_kwh']:.2f}",
            f"{item['monthly_cost']:.2f}",
        ])
    print(_format_table(headers, rows, alignments))

    ranked_data = rank_appliances(appliances, rate, period="monthly")
    display_share_bar_chart(
        ranked_data["ranked"],
        title="MONTHLY CONSUMPTION SHARE (%)",
    )


def display_share_bar_chart(ranked_items, title="CONSUMPTION SHARE (%)"):
    """Display a horizontal '#' ASCII bar chart for appliance % shares."""
    print_section(title)
    if not ranked_items:
        print("No data to chart.")
        return

    max_share = max((item["share_percent"] for item in ranked_items), default=0.0)
    name_width = max(len(item["name"]) for item in ranked_items)
    name_width = max(name_width, 10)

    for item in ranked_items:
        bar = _ascii_bar(item["share_percent"], max_share if max_share > 0 else 100.0, width=30)
        print(
            f"  {item['name'].ljust(name_width)} | {bar.ljust(30)} "
            f"{item['share_percent']:5.1f}% ({item['monthly_kwh']:.2f} kWh)"
        )


def display_ranked_analysis(
    ranked_result,
    title="APPLIANCE CONSUMPTION RANKING (HIGHEST TO LOWEST)",
):
    """Display ranked appliances with kWh, PHP cost, % share, and bar chart."""
    print_section(title)
    ranked = ranked_result["ranked"]
    if not ranked:
        print("No matching appliances to analyze.")
        return

    headers = [
        "Rank",
        "ID",
        "Appliance",
        "Monthly kWh",
        "Monthly Cost",
        "Share %",
    ]
    alignments = [">", ">", "<", ">", ">", ">"]
    rows = []
    for item in ranked:
        rows.append([
            item["rank"],
            item["id"],
            item["name"],
            f"{item['monthly_kwh']:.3f}",
            f"PHP {item['monthly_cost']:.2f}",
            f"{item['share_percent']:.1f}%",
        ])
    print(_format_table(headers, rows, alignments))
    print(
        f"Selection Total: {ranked_result['total_kwh']:.3f} kWh/month | "
        f"PHP {ranked_result['total_cost']:.2f}/month "
        f"(at PHP {ranked_result['rate']:.2f}/kWh)"
    )

    display_share_bar_chart(ranked, title="SELECTION SHARE BAR CHART")


def display_appliance_weekly_chart(metrics):
    """Display a per-appliance Mon-Sun horizontal '#' bar chart."""
    print_section(f"MON-SUN USAGE PROFILE: {metrics['name']} ({metrics['power_watts']:.0f} W)")
    hours_list = metrics["daily_hours"]
    kwh_list = metrics["mon_sun_kwh"]
    max_hours = max(hours_list) if hours_list else 0.0

    for idx, day in enumerate(DAYS_OF_WEEK):
        hrs = hours_list[idx]
        kwh = kwh_list[idx]
        bar = _ascii_bar(hrs, max_hours if max_hours > 0 else 24.0, width=28)
        print(f"  {day} | {bar.ljust(28)} {hrs:5.2f} hrs ({kwh:6.3f} kWh)")

    print(
        f"  Weekly Total: {metrics['weekly_hours']:.2f} hrs | "
        f"{metrics['weekly_kwh']:.3f} kWh | PHP {metrics['weekly_cost']:.2f}"
    )


def display_what_if_result(simulation):
    """Display Original vs. Proposed comparison and savings for What-If."""
    orig = simulation["original"]
    prop = simulation["proposed"]

    print_section(f"WHAT-IF SIMULATION RESULT: {orig['name']}")
    headers = ["Scenario", "Avg Hrs/Day", "Days/Mo", "Monthly kWh", "Monthly Cost"]
    alignments = ["<", ">", ">", ">", ">"]
    rows = [
        [
            "Original",
            f"{orig['avg_daily_hours']:.2f}",
            orig["days_per_month"],
            f"{orig['monthly_kwh']:.3f}",
            f"PHP {orig['monthly_cost']:.2f}",
        ],
        [
            "Proposed",
            f"{prop['avg_daily_hours']:.2f}",
            prop["days_per_month"],
            f"{prop['monthly_kwh']:.3f}",
            f"PHP {prop['monthly_cost']:.2f}",
        ],
    ]
    print(_format_table(headers, rows, alignments))

    kwh_saved = simulation["kwh_saved"]
    cost_saved = simulation["cost_saved"]
    pct = simulation["percent_change"]

    if kwh_saved > 0:
        print(
            f"Potential Monthly Savings: {kwh_saved:.3f} kWh "
            f"(PHP {cost_saved:.2f}, {abs(pct):.1f}% reduction)"
        )
    elif kwh_saved < 0:
        print(
            f"Projected Monthly Increase: +{abs(kwh_saved):.3f} kWh "
            f"(+PHP {abs(cost_saved):.2f}, +{abs(pct):.1f}%)"
        )
    else:
        print("No change in monthly energy consumption or cost.")


def display_tips(tips):
    """Display numbered rule-based energy-saving tips."""
    print_section("ENERGY-SAVING TIPS")
    if not tips:
        print("  No tips available.")
        return
    for idx, tip in enumerate(tips, start=1):
        print(f"  {idx}. {tip}")


def display_appliance_bank(appliances):
    """Display the regular appliances list and their standard power rates."""
    print_section("REGULAR APPLIANCES (STANDARD POWER RATES)")
    if not appliances:
        print("No preset appliances available.")
        return

    headers = ["Appliance", "Standard Power"]
    alignments = ["<", ">"]
    rows = [
        [item["name"], f"{item['standard_watts']} W"]
        for item in appliances
    ]
    print(_format_table(headers, rows, alignments))
