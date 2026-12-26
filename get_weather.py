import csv
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests

weather_address = "https://previous-runs-api.open-meteo.com/v1/forecast"
raw_folder = Path("data/raw_weather")

# archive has wind at 100 meters from this day on
very_first_day = date(2024, 3, 8)
days_in_block = 90
seconds_between_questions = 2

# three weather services: europe, germany, america
model_names = {"ecmwf": "ecmwf_ifs025", "icon": "icon_seamless", "gfs": "gfs_seamless"}

# day1 is what they said 1 day before, day2 is what they said 2 days before
value_names = {
    "speed_day1": "wind_speed_100m_previous_day1",
    "speed_day2": "wind_speed_100m_previous_day2",
    "direction_day1": "wind_direction_100m_previous_day1",
    "direction_day2": "wind_direction_100m_previous_day2",
}


def read_places():
    with open("places.csv", newline="") as file:
        return list(csv.DictReader(file))


def count_file(block_file):
    number_of_hours = 0
    number_of_empty = 0
    if block_file.exists():
        with open(block_file, newline="") as file:
            for row in csv.DictReader(file):
                number_of_hours += 1
                number_of_empty += list(row.values()).count("")
    return number_of_hours, number_of_empty


def ask_with_patience(place, first_day, last_day):
    question = {
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "start_date": first_day.isoformat(),
        "end_date": last_day.isoformat(),
        "hourly": ",".join(value_names.values()),
        "models": ",".join(model_names.values()),
        "wind_speed_unit": "ms",
        "timezone": "UTC",
    }
    for try_number in range(1, 6):
        try:
            answer = requests.get(weather_address, params=question, timeout=180)
            answer.raise_for_status()
            return answer.json()["hourly"]
        except requests.RequestException as problem:
            status = problem.response.status_code if problem.response is not None else "no answer"
            print(f"  problem: {status}. i wait one minute and try again, {try_number} of 5")
            time.sleep(60)
    print("weather site does not answer now. run same command again later, finished blocks stay")
    sys.exit(1)


def save_block(block_file, hourly):
    # name in answer is long, like wind_speed_100m_previous_day1_ecmwf_ifs025
    long_names = {}
    for short_model, long_model in model_names.items():
        for short_value, long_value in value_names.items():
            long_names[f"{short_model}_{short_value}"] = f"{long_value}_{long_model}"

    with open(block_file, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["hour_utc"] + list(long_names.keys()))
        for position, hour in enumerate(hourly["time"]):
            values = [hourly[long_name][position] for long_name in long_names.values()]
            writer.writerow([hour.replace("T", " ")] + values)


def get_place(place, last_day_of_all):
    hours_of_place = 0
    empty_of_place = 0
    first_day = very_first_day
    print(f"{place['place']:12}", end="", flush=True)

    while first_day <= last_day_of_all:
        last_day = min(first_day + timedelta(days=days_in_block - 1), last_day_of_all)
        wanted_hours = ((last_day - first_day).days + 1) * 24
        block_file = raw_folder / f"{place['place']}_{first_day}.csv"

        number_of_hours, number_of_empty = count_file(block_file)
        if number_of_hours != wanted_hours:
            hourly = ask_with_patience(place, first_day, last_day)
            save_block(block_file, hourly)
            number_of_hours, number_of_empty = count_file(block_file)
            time.sleep(seconds_between_questions)

        hours_of_place += number_of_hours
        empty_of_place += number_of_empty
        print(".", end="", flush=True)
        first_day = last_day + timedelta(days=1)

    print(f"  {hours_of_place:,} hours, {empty_of_place} empty values")
    return hours_of_place


if __name__ == "__main__":
    raw_folder.mkdir(parents=True, exist_ok=True)
    yesterday = datetime.now(timezone.utc).date() - timedelta(days=1)
    places = read_places()

    hours_of_all = 0
    for place in places:
        hours_of_all += get_place(place, yesterday)

    values_in_hour = len(model_names) * len(value_names)
    print()
    print("places:", len(places))
    print("days:", (yesterday - very_first_day).days + 1)
    print(f"weather values: {hours_of_all * values_in_hour:,}")
