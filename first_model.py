from sklearn.ensemble import HistGradientBoostingRegressor

from days import get_average_miss, get_learning_days, get_practice_days, read_table
from simple_rules import eirgrid_corrected, wind_list


def get_speed_columns(rows):
    # ten places, three weather services, so 30 columns
    speed_names = [name for name in rows.columns if name.endswith("_speed")]
    return rows[speed_names]


if __name__ == "__main__":
    table = read_table()
    learning_days = get_learning_days(table)
    practice_days = get_practice_days(table)

    # model makes many small trees, each new tree repairs mistakes of trees before
    # random_state makes result same every time
    model = HistGradientBoostingRegressor(random_state=1)
    model.fit(get_speed_columns(learning_days), learning_days["real_wind"])

    forecast_of_learning = model.predict(get_speed_columns(learning_days))
    forecast_of_practice = model.predict(get_speed_columns(practice_days))

    real_wind = practice_days["real_wind"]
    misses = {
        "wind list": get_average_miss(real_wind, wind_list(learning_days, practice_days)),
        "first model": get_average_miss(real_wind, forecast_of_practice),
        "eirgrid corrected": get_average_miss(real_wind, eirgrid_corrected(learning_days, practice_days)),
    }

    print("average miss on practice days, in megawatt")
    print()
    for name, average_miss in misses.items():
        bar = "█" * round(average_miss / 10)
        print(f"{name:18} {average_miss:4,.0f}  {bar}")

    miss_on_learning = get_average_miss(learning_days["real_wind"], forecast_of_learning)
    print()
    print("trees in model:", model.n_iter_)
    print(f"miss on days it knows:      {miss_on_learning:4,.0f}")
    print(f"miss on days it never saw:  {misses['first model']:4,.0f}")
