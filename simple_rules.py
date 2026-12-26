import pandas

from days import count_days, first_exam_day, get_average_miss, get_learning_days, get_practice_days
from days import last_exam_day, read_table

# at 21:00 utc last complete hour is 20:00 to 21:00
last_known_hour = 20


def always_average(learning_days, days_to_forecast):
    average_wind = learning_days["real_wind"].mean()
    return pandas.Series(average_wind, index=days_to_forecast.index)


def tomorrow_like_today(table, days_to_forecast):
    known_wind = table["real_wind"].to_dict()
    forecasts = []
    for hour in days_to_forecast.index:
        # hours 21, 22 and 23 of today are not over yet, so take yesterday
        days_back = 1 if hour.hour <= last_known_hour else 2
        while hour - pandas.Timedelta(days=days_back) not in known_wind:
            days_back += 1
        forecasts.append(known_wind[hour - pandas.Timedelta(days=days_back)])
    return pandas.Series(forecasts, index=days_to_forecast.index)


def get_average_speed(rows):
    speed_names = [name for name in rows.columns if name.endswith("_speed")]
    return rows[speed_names].mean(axis=1)


def wind_list(learning_days, days_to_forecast):
    # 7.4 meters per second goes in group 7, group gives its average power
    group_of_learning = get_average_speed(learning_days).astype(int)
    power_of_group = learning_days["real_wind"].groupby(group_of_learning).mean()

    strongest_group = power_of_group.index.max()
    group_of_forecast = get_average_speed(days_to_forecast).astype(int).clip(upper=strongest_group)
    return group_of_forecast.map(power_of_group)


def learn_eirgrid_list(learning_days):
    # eirgrid says what wind farms could make, but grid often tells them to make less
    # same trick as wind list: group is 250 megawatt wide, and gives average real power
    group_of_learning = (learning_days["eirgrid_newest"] // 250).astype(int)
    return learning_days["real_wind"].groupby(group_of_learning).mean()


def correct_eirgrid(eirgrid_list, forecast_of_eirgrid):
    strongest_group = eirgrid_list.index.max()
    group_of_forecast = (forecast_of_eirgrid // 250).clip(upper=strongest_group)
    return group_of_forecast.map(eirgrid_list)


def eirgrid_corrected(learning_days, days_to_forecast):
    return correct_eirgrid(learn_eirgrid_list(learning_days), days_to_forecast["eirgrid_newest"])


if __name__ == "__main__":
    table = read_table()
    learning_days = get_learning_days(table)
    practice_days = get_practice_days(table)
    real_wind = practice_days["real_wind"]

    print("learning days: ", count_days(learning_days))
    print("practice days: ", count_days(practice_days))
    print("exam days:     ", count_days(table[table.index >= first_exam_day]), " locked")
    print("                 ", first_exam_day, "to", last_exam_day)

    forecasts = {
        "always average": always_average(learning_days, practice_days),
        "tomorrow like today": tomorrow_like_today(table, practice_days),
        "wind list": wind_list(learning_days, practice_days),
        "eirgrid": practice_days["eirgrid_newest"],
        "eirgrid corrected": eirgrid_corrected(learning_days, practice_days),
    }

    print()
    print("practice days, in megawatt")
    print()
    print("                      miss  too high")
    for name, forecast in forecasts.items():
        average_miss = get_average_miss(real_wind, forecast)
        too_high = (forecast - real_wind).mean()
        bar = "█" * round(average_miss / 25)
        print(f"{name:20} {average_miss:5,.0f} {too_high:9,.0f}  {bar}")
