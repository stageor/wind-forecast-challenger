import csv
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

from eirgrid import get_rows

raw_folder = Path("data/raw_wind")
very_first_day = date(2024, 3, 1)

# month of eirgrid is always last 30 days before end date, also in january
days_in_block = 30

# eirgrid lets everybody use data for free, so we ask slowly
seconds_between_questions = 5


def get_day_of_time(time_text):
    return datetime.strptime(time_text[:11], "%d-%b-%Y").date()


def count_days_in_file(block_file):
    if not block_file.exists():
        return 0
    days = set()
    with open(block_file, newline="") as file:
        for row in csv.DictReader(file):
            days.add(row["wind_time_ireland"][:11])
    return len(days)


def ask_with_patience(first_day, last_day):
    for try_number in range(1, 6):
        try:
            return get_rows("month", first_day, last_day)
        except requests.RequestException as problem:
            status = problem.response.status_code if problem.response is not None else "no answer"
            if status == 403:
                print("eirgrid wants us to slow down. run same command again in one hour")
                sys.exit(1)
            print(f"  problem: {status}. i wait and try again, {try_number} of 5")
            time.sleep(seconds_between_questions * 4)
    print("eirgrid does not answer now. run same command again later, finished blocks stay")
    sys.exit(1)


def save_block(block_file, rows, first_day, last_day):
    rows_to_save = []
    for row in rows:
        if first_day <= get_day_of_time(row["EffectiveTime"]) <= last_day:
            rows_to_save.append([row["EffectiveTime"], row["FieldName"], row["Value"]])

    with open(block_file, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["wind_time_ireland", "name", "megawatt"])
        writer.writerows(rows_to_save)


def get_all_blocks(last_day_of_all):
    first_day = very_first_day
    while first_day <= last_day_of_all:
        last_day = min(first_day + timedelta(days=days_in_block - 1), last_day_of_all)
        wanted_days = (last_day - first_day).days + 1
        block_file = raw_folder / f"{first_day}.csv"
        block_name = f"{first_day} to {last_day}"

        # answer can be older copy, so newest block is always asked again
        block_is_old = last_day < last_day_of_all - timedelta(days=2)

        if block_is_old and count_days_in_file(block_file) == wanted_days:
            print(block_name, " already here")
        else:
            rows = ask_with_patience(first_day, last_day)
            save_block(block_file, rows, first_day, last_day)
            days_that_came = count_days_in_file(block_file)
            remark = "" if days_that_came == wanted_days else f"  only {days_that_came} came"
            print(block_name, f" {wanted_days} days{remark}")
            time.sleep(seconds_between_questions)

        first_day = last_day + timedelta(days=1)


def show_summary():
    days = set()
    number_of_values = 0
    number_of_empty = 0
    strongest_wind = 0
    time_of_strongest_wind = ""

    for block_file in sorted(raw_folder.glob("*.csv")):
        with open(block_file, newline="") as file:
            for row in csv.DictReader(file):
                if row["name"] != "WIND_ACTUAL":
                    continue
                days.add(row["wind_time_ireland"][:11])
                if row["megawatt"] == "":
                    number_of_empty += 1
                    continue
                number_of_values += 1
                if float(row["megawatt"]) > strongest_wind:
                    strongest_wind = float(row["megawatt"])
                    time_of_strongest_wind = row["wind_time_ireland"]

    print()
    print(f"days:            {len(days):,}")
    print(f"real values:     {number_of_values:,}")
    print(f"empty values:    {number_of_empty:,}")
    print(f"strongest wind:  {strongest_wind:,.0f} megawatt, {time_of_strongest_wind[:17]}")


if __name__ == "__main__":
    raw_folder.mkdir(parents=True, exist_ok=True)
    today = datetime.now(ZoneInfo("Europe/Dublin")).date()
    get_all_blocks(today - timedelta(days=1))
    show_summary()
