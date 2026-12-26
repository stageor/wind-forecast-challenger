import numpy
import pandas

model_names = ["ecmwf", "icon", "gfs"]


def get_speeds(rows):
    speed_names = [name for name in rows.columns if name.endswith("_speed")]
    return rows[speed_names]


def get_directions(rows):
    # 359 degrees and 1 degree are nearly same wind, but numbers are far apart
    # so angle becomes two numbers: how much from north, how much from east
    columns = {}
    for name in rows.columns:
        if name.endswith("_direction"):
            angle = numpy.deg2rad(rows[name])
            columns[name + "_north"] = numpy.cos(angle)
            columns[name + "_east"] = numpy.sin(angle)
    return pandas.DataFrame(columns, index=rows.index)


def get_clock(rows):
    # grid takes less wind in night and on weekend, when people need less electricity
    columns = pandas.DataFrame(index=rows.index)
    columns["hour"] = rows.index.hour
    columns["weekday"] = rows.index.day_of_week
    columns["day_of_year"] = rows.index.day_of_year
    return columns


def get_averages(rows):
    speeds = get_speeds(rows)
    columns = pandas.DataFrame(index=rows.index)
    for model_name in model_names:
        names_of_model = [name for name in speeds.columns if f"_{model_name}_" in name]
        columns[model_name + "_average"] = speeds[names_of_model].mean(axis=1)
    # big number means weather services do not agree
    columns["disagreement"] = columns.std(axis=1)
    columns["average"] = speeds.mean(axis=1)
    return columns


def get_same_day(rows):
    average_speed = get_speeds(rows).mean(axis=1)
    day = rows.index.date
    speed_of_hour = average_speed.to_dict()

    columns = pandas.DataFrame(index=rows.index)
    for hours_away in [-3, -1, 1, 3]:
        values = []
        for hour in rows.index:
            other_hour = hour + pandas.Timedelta(hours=hours_away)
            # never look into other day, its forecast is made later than mine
            if other_hour.date() == hour.date() and other_hour in speed_of_hour:
                values.append(speed_of_hour[other_hour])
            else:
                values.append(speed_of_hour[hour])
        columns[f"hour_{hours_away}"] = values

    speeds_of_day = average_speed.groupby(day)
    columns["day_average"] = speeds_of_day.transform("mean")
    columns["day_strongest"] = speeds_of_day.transform("max")
    columns["day_weakest"] = speeds_of_day.transform("min")
    return columns


column_groups = {
    "speeds": get_speeds,
    "directions": get_directions,
    "clock": get_clock,
    "averages": get_averages,
    "same day": get_same_day,
}


def make_columns(rows, group_names):
    tables = []
    for group_name in group_names:
        make_group = column_groups[group_name]
        tables.append(make_group(rows))
    return pandas.concat(tables, axis=1)
