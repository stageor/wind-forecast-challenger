import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from eirgrid import get_rows

seen_file = Path("data/eirgrid_seen.csv")


def get_values_of_hour(rows, field_name, hour):
    values = []
    for row in rows:
        # time looks like 26-Dec-2026 01:45:00
        hour_of_row = int(row["EffectiveTime"][12:14])
        if row["FieldName"] == field_name and hour_of_row == hour:
            if row["Value"] is not None:
                values.append(row["Value"])
    return values


def show_yesterday(day):
    rows = get_rows("day", day, day)
    all_misses = []

    print("yesterday,", day.strftime("%d %B %Y"))
    print()
    print("hour    real  eirgrid   miss")
    for hour in range(24):
        real_values = get_values_of_hour(rows, "WIND_ACTUAL", hour)
        forecast_values = get_values_of_hour(rows, "WIND_FCAST", hour)
        if len(real_values) == 0 or len(forecast_values) == 0:
            print(f"{hour:02}:00   nothing came")
            continue

        real_wind = sum(real_values) / len(real_values)
        forecast_wind = sum(forecast_values) / len(forecast_values)
        miss = abs(real_wind - forecast_wind)
        all_misses.append(miss)
        bar = "█" * round(real_wind / 150)
        print(f"{hour:02}:00  {real_wind:6,.0f}  {forecast_wind:7,.0f}  {miss:5,.0f}  {bar}")

    average_miss = sum(all_misses) / len(all_misses)
    print()
    print(f"eirgrid missed by {average_miss:,.0f} megawatt on average")


def save_tomorrow(day):
    rows = get_rows("day", day, day)
    seen_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")

    forecast_rows = []
    for row in rows:
        if row["FieldName"] == "WIND_FCAST" and row["Value"] is not None:
            forecast_rows.append([seen_at, row["EffectiveTime"], row["Value"]])

    print()
    print("tomorrow,", day.strftime("%d %B %Y"))
    if len(forecast_rows) == 0:
        print("eirgrid has no forecast yet")
        return

    file_is_new = not seen_file.exists()
    seen_file.parent.mkdir(exist_ok=True)
    with open(seen_file, "a", newline="") as file:
        writer = csv.writer(file)
        if file_is_new:
            writer.writerow(["seen_at_utc", "wind_time_ireland", "megawatt"])
        writer.writerows(forecast_rows)

    values = [forecast_row[2] for forecast_row in forecast_rows]
    print(f"eirgrid says {sum(values) / len(values):,.0f} megawatt on average")
    print(f"saved {len(forecast_rows)} numbers in {seen_file}")


if __name__ == "__main__":
    today = datetime.now(ZoneInfo("Europe/Dublin")).date()
    show_yesterday(today - timedelta(days=1))
    save_tomorrow(today + timedelta(days=1))
