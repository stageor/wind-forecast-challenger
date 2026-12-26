import csv
import sys
from pathlib import Path

import pandas

raw_folder = Path("data/raw_weather")
wind_file = Path("data/wind_hours.csv")
table_file = Path("data/table.csv")

model_names = ["ecmwf", "icon", "gfs"]

# my forecast for tomorrow is made at 21:00 utc, evening before
# at this time newest finished weather forecast is from 12:00
# for hours before 18:00 day1 is old enough, later hours must take day2
first_hour_with_day2 = 18


def read_places():
    with open("places.csv", newline="") as file:
        return [row["place"] for row in csv.DictReader(file)]


def read_weather_of_place(place):
    tables = []
    for block_file in sorted(raw_folder.glob(f"{place}_*.csv")):
        tables.append(pandas.read_csv(block_file, parse_dates=["hour_utc"]))
    if len(tables) == 0:
        print("no weather for", place, "run get_weather.py first")
        sys.exit(1)
    return pandas.concat(tables).set_index("hour_utc")


def keep_only_what_i_could_know(weather, place):
    must_take_day2 = weather.index.hour >= first_hour_with_day2
    known_weather = pandas.DataFrame(index=weather.index)
    for model_name in model_names:
        for value_name in ["speed", "direction"]:
            day1 = weather[f"{model_name}_{value_name}_day1"]
            day2 = weather[f"{model_name}_{value_name}_day2"]
            known_weather[f"{place}_{model_name}_{value_name}"] = day1.where(~must_take_day2, day2)
    return known_weather


def show_power_curve(table):
    speed_names = [name for name in table.columns if name.endswith("_speed")]
    average_speed = table[speed_names].mean(axis=1)

    print()
    print("wind in forecast      real power")
    for slowest in range(0, 20, 2):
        rows = table[(average_speed >= slowest) & (average_speed < slowest + 2)]
        if len(rows) < 20:
            continue
        average_power = rows["real_wind"].mean()
        bar = "█" * round(average_power / 100)
        print(f"{slowest:2} to {slowest + 2:2} m per second  {average_power:5,.0f}  {bar}")


if __name__ == "__main__":
    all_tables = [pandas.read_csv(wind_file, parse_dates=["hour_utc"]).set_index("hour_utc")]
    hours_of_each_place = {}
    for place in read_places():
        weather = read_weather_of_place(place)
        hours_of_each_place[place] = len(weather)
        all_tables.append(keep_only_what_i_could_know(weather, place))

    if len(set(hours_of_each_place.values())) > 1:
        print("download is not complete, run get_weather.py again")
        print(hours_of_each_place)
        sys.exit(1)

    # inner means: hour stays only when wind and weather are both there
    table = pandas.concat(all_tables, axis=1, join="inner").sort_index()
    table.to_csv(table_file, date_format="%Y-%m-%d %H:%M")

    print(f"hours in table:   {len(table):,}")
    print("weather columns: ", len(table.columns) - 2)
    print("empty values:    ", table.isna().sum().sum())
    print("first hour:      ", table.index[0].strftime("%d %B %Y, %H:%M"))
    print("last hour:       ", table.index[-1].strftime("%d %B %Y, %H:%M"))
    show_power_curve(table)
