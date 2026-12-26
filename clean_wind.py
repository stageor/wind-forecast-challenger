from pathlib import Path

import pandas

raw_folder = Path("data/raw_wind")
clean_file = Path("data/wind_hours.csv")

# wind never gives same number for two hours, so sensor is stuck then
values_in_two_hours = 8

# hour has four values, one may be missing
fewest_values_in_hour = 3


def read_raw_files():
    tables = []
    for block_file in sorted(raw_folder.glob("*.csv")):
        tables.append(pandas.read_csv(block_file))
    table = pandas.concat(tables, ignore_index=True)
    table["time_ireland"] = pandas.to_datetime(table["wind_time_ireland"], format="%d-%b-%Y %H:%M:%S")
    return table


def add_world_time(table):
    # spring: clock jumps from 01:00 to 02:00, this hour does not exist
    # autumn: 01:00 comes two times, nobody can say which one it is
    # both get no world time, and go out later
    irish_time = table["time_ireland"].dt.tz_localize("Europe/Dublin", nonexistent="NaT", ambiguous="NaT")
    table["time_utc"] = irish_time.dt.tz_convert("UTC")
    return table


def remove_stuck_values(real_table):
    # new group starts each time when value changes
    group_number = (real_table["megawatt"] != real_table["megawatt"].shift()).cumsum()
    size_of_group = real_table.groupby(group_number)["megawatt"].transform("size")
    is_stuck = size_of_group >= values_in_two_hours

    stuck_rows = real_table[is_stuck]
    real_table.loc[is_stuck, "megawatt"] = None
    return real_table, stuck_rows


def make_hours(table):
    full_rows = table[table["megawatt"].notna() & table["time_utc"].notna()]
    values_by_hour = full_rows.groupby(full_rows["time_utc"].dt.floor("h"))["megawatt"]
    average_of_hour = values_by_hour.mean()
    number_of_values = values_by_hour.size()
    return average_of_hour[number_of_values >= fewest_values_in_hour]


def show_empty_values(real_table):
    empty_rows = real_table[real_table["megawatt"].isna()]
    hour_does_not_exist = empty_rows["time_utc"].isna()

    print("empty values:", len(empty_rows))
    print("  from spring, when this hour does not exist:", hour_does_not_exist.sum())
    print("  really missing:", (~hour_does_not_exist).sum())
    for missing_time in empty_rows[~hour_does_not_exist]["time_ireland"]:
        print("     ", missing_time.strftime("%d %B %Y, %H:%M"))


def show_stuck_values(stuck_rows):
    print()
    print("stuck values:", len(stuck_rows))
    if len(stuck_rows) > 0:
        first_time = stuck_rows["time_ireland"].min().strftime("%d %B %Y, %H:%M")
        last_time = stuck_rows["time_ireland"].max().strftime("%H:%M")
        value = stuck_rows["megawatt"].iloc[0]
        print(f"   from {first_time} to {last_time} always {value:.0f} megawatt")


if __name__ == "__main__":
    table = add_world_time(read_raw_files())
    real_table = table[table["name"] == "WIND_ACTUAL"].copy()
    forecast_table = table[table["name"] == "WIND_FCAST"].copy()

    show_empty_values(real_table)
    real_table, stuck_rows = remove_stuck_values(real_table)
    show_stuck_values(stuck_rows)

    hours = pandas.DataFrame()
    hours["real_wind"] = make_hours(real_table)
    hours["eirgrid_newest"] = make_hours(forecast_table)
    hours = hours.round(1)
    hours.index.name = "hour_utc"
    hours.to_csv(clean_file, date_format="%Y-%m-%d %H:%M")

    first_hour = table["time_utc"].min()
    last_hour = table["time_utc"].max().floor("h")
    all_hours = len(pandas.date_range(first_hour, last_hour, freq="h"))
    print()
    print(f"hours since march 2024:  {all_hours:,}")
    print(f"clean hours:             {len(hours):,}")
    print(f"hours that went out:     {all_hours - len(hours):,}")
    print("saved in", clean_file)
