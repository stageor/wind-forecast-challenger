import csv
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import joblib
import pandas
import requests

from clean_wind import add_world_time, make_hours
from eirgrid import get_rows
from my_model import ask_my_model
from simple_rules import correct_eirgrid

weather_address = "https://api.open-meteo.com/v1/forecast"
model_file = Path("model/my_model.joblib")
forecast_folder = Path("forecasts")
model_names = {"ecmwf": "ecmwf_ifs025", "icon": "icon_seamless", "gfs": "gfs_seamless"}

# weather run of 12:00 is finished at about 20:30, before this hour forecast is only shown and not saved
first_hour_to_save = 20


def ask_weather(place, day):
    question = {
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "start_date": day.isoformat(),
        "end_date": day.isoformat(),
        "hourly": "wind_speed_100m,wind_direction_100m",
        "models": ",".join(model_names.values()),
        "wind_speed_unit": "ms",
        "timezone": "UTC",
    }
    for try_number in range(1, 6):
        try:
            answer = requests.get(weather_address, params=question, timeout=60)
            answer.raise_for_status()
            return answer.json()["hourly"]
        except requests.RequestException as problem:
            print(f"  weather problem, try {try_number} of 5:", problem)
            time.sleep(30)
    print("weather site does not answer")
    sys.exit(1)


def get_weather(day):
    with open("places.csv", newline="") as file:
        places = list(csv.DictReader(file))

    # same columns in same order as in table for learning
    columns = {}
    for place in places:
        hourly = ask_weather(place, day)
        for short_name, long_name in model_names.items():
            name = f"{place['place']}_{short_name}"
            columns[f"{name}_speed"] = hourly[f"wind_speed_100m_{long_name}"]
            columns[f"{name}_direction"] = hourly[f"wind_direction_100m_{long_name}"]
    hours = pandas.date_range(day, periods=24, freq="h")
    return pandas.DataFrame(columns, index=hours)


def get_eirgrid(day):
    # irish day is one hour away from utc day in summer, so take next day too
    next_day = day + timedelta(days=1)
    rows = get_rows("day", day, day) + get_rows("day", next_day, next_day)
    table = pandas.DataFrame(rows).rename(columns={"FieldName": "name", "Value": "megawatt"})
    table["megawatt"] = pandas.to_numeric(table["megawatt"])
    table["time_ireland"] = pandas.to_datetime(table["EffectiveTime"], format="%d-%b-%Y %H:%M:%S")

    forecast = make_hours(add_world_time(table[table["name"] == "WIND_FCAST"].copy()))
    forecast.index = forecast.index.tz_localize(None)
    return forecast


def show(result, day):
    print()
    print("wind power in ireland,", day.strftime("%d %B %Y"), "in megawatt")
    print()
    print("utc     mine  eirgrid  eirgrid corrected")
    for hour, row in result.iterrows():
        bar = "█" * round(row["my_forecast"] / 100)
        print(
            f"{hour:%H:%M}  {row['my_forecast']:5,.0f}  {row['eirgrid']:7,.0f}  "
            f"{row['eirgrid_corrected']:17,.0f}  {bar}"
        )
    averages = result[["my_forecast", "eirgrid", "eirgrid_corrected"]].mean()
    print()
    print(
        f"day    {averages['my_forecast']:5,.0f}  {averages['eirgrid']:7,.0f}  "
        f"{averages['eirgrid_corrected']:17,.0f}  average"
    )


if __name__ == "__main__":
    now = datetime.now(timezone.utc)
    tomorrow = now.date() + timedelta(days=1)
    forecast_file = forecast_folder / f"{tomorrow}.csv"
    if forecast_file.exists():
        print("forecast for", tomorrow, "is already saved, i never change it")
        sys.exit(0)

    everything = joblib.load(model_file)
    weather = get_weather(tomorrow)
    speed_names = [name for name in weather.columns if name.endswith("_speed")]

    result = pandas.DataFrame(index=weather.index)
    result.index.name = "hour_utc"
    result["my_forecast"] = ask_my_model(everything["my_model"], weather).clip(lower=0)
    result["eirgrid"] = get_eirgrid(tomorrow)
    result["eirgrid_corrected"] = correct_eirgrid(everything["eirgrid_list"], result["eirgrid"])
    result["average_wind"] = weather[speed_names].mean(axis=1)
    result["made_at_utc"] = now.strftime("%Y-%m-%d %H:%M")
    result = result.round(1)
    show(result, tomorrow)

    print()
    if now.hour >= first_hour_to_save:
        forecast_folder.mkdir(exist_ok=True)
        result.to_csv(forecast_file, date_format="%Y-%m-%d %H:%M")
        print("saved in", forecast_file)
    else:
        print("only shown, not saved. real forecast is saved after 20:00 utc, with newer weather")
