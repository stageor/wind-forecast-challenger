import pandas

from clean_wind import add_world_time, read_raw_files

big_jump = 150


if __name__ == "__main__":
    table = add_world_time(read_raw_files())
    forecast = table[(table["name"] == "WIND_FCAST") & table["time_utc"].notna()].copy()
    forecast = forecast.sort_values("time_utc")

    # jump is difference between this value and value 15 minutes before
    forecast["jump"] = forecast["megawatt"].diff().abs()
    is_next_value = forecast["time_utc"].diff() == pandas.Timedelta(minutes=15)
    big_jumps = forecast[is_next_value & (forecast["jump"] > big_jump)]
    times_of_day = big_jumps["time_utc"].dt.strftime("%H:%M")

    print()
    print(f"when does forecast of eirgrid jump by more than {big_jump} megawatt?")
    print()
    number_in_four_times = 0
    for time_of_day in ["00:00", "06:00", "12:00", "18:00"]:
        number_of_jumps = (times_of_day == time_of_day).sum()
        number_in_four_times += number_of_jumps
        bar = "█" * round(number_of_jumps / 5)
        print(f"{time_of_day}  {number_of_jumps:4}  {bar}")
    average_of_others = (len(big_jumps) - number_in_four_times) / 92
    print(f"other  {average_of_others:3.0f}  average of all other 92 times of day")
