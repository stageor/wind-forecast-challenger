import time
from datetime import timedelta

import pandas

from clean_wind import add_world_time, make_hours, remove_stuck_values
from eirgrid import get_rows


def make_hours_from_rows(rows, name):
    # rows come directly from eirgrid, name is WIND_ACTUAL or WIND_FCAST
    table = pandas.DataFrame(rows).rename(columns={"FieldName": "name", "Value": "megawatt"})
    table = table[table["name"] == name].copy()
    table["megawatt"] = pandas.to_numeric(table["megawatt"])
    table["time_ireland"] = pandas.to_datetime(table["EffectiveTime"], format="%d-%b-%Y %H:%M:%S")
    if name == "WIND_ACTUAL":
        table, stuck_rows = remove_stuck_values(table)

    hours = make_hours(add_world_time(table))
    hours.index = hours.index.tz_localize(None)
    return hours


def get_live_hours(name, first_day, last_day):
    # irish day is one hour away from utc day in summer, so take one day more
    rows = []
    day = first_day
    while day <= last_day + timedelta(days=1):
        rows += get_rows("day", day, day)
        time.sleep(1)
        day += timedelta(days=1)
    return make_hours_from_rows(rows, name)
