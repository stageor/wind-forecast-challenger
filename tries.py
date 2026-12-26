import os

# mlflow sends usage numbers to its makers, i switch this off
os.environ["MLFLOW_DISABLE_TELEMETRY"] = "true"

import mlflow
from sklearn.ensemble import HistGradientBoostingRegressor

from columns import make_columns
from days import get_average_miss, get_learning_days, get_practice_days, read_table
from luck import get_miss_by_day, get_range_of_lead
from simple_rules import eirgrid_corrected

normal_settings = {"learning_rate": 0.1, "max_iter": 100}

# many small steps, and each tree sees only 30 percent of columns
careful_settings = {
    "loss": "absolute_error",
    "learning_rate": 0.03,
    "max_iter": 600,
    "max_features": 0.3,
    "min_samples_leaf": 60,
    "l2_regularization": 5,
}

all_groups = ["speeds", "directions", "clock", "averages", "same day"]

tries = {
    "1 speeds": (all_groups[:1], normal_settings),
    "2 + directions": (all_groups[:2], normal_settings),
    "3 + clock": (all_groups[:3], normal_settings),
    "4 + averages": (all_groups[:4], normal_settings),
    "5 + same day": (all_groups, normal_settings),
    "6 careful learning": (all_groups, careful_settings),
}


def run_try(name, group_names, settings, learning_days, practice_days):
    learning_columns = make_columns(learning_days, group_names)
    practice_columns = make_columns(practice_days, group_names)

    model = HistGradientBoostingRegressor(random_state=1, **settings)
    model.fit(learning_columns, learning_days["real_wind"])
    forecast = model.predict(practice_columns)

    miss_on_practice = get_average_miss(practice_days["real_wind"], forecast)
    miss_on_learning = get_average_miss(learning_days["real_wind"], model.predict(learning_columns))

    with mlflow.start_run(run_name=name):
        mlflow.log_param("column_groups", ", ".join(group_names))
        mlflow.log_param("number_of_columns", len(learning_columns.columns))
        mlflow.log_params(settings)
        mlflow.log_metric("miss_on_practice", miss_on_practice)
        mlflow.log_metric("miss_on_learning", miss_on_learning)
    return miss_on_practice, forecast


def compare_with_eirgrid(real_wind, forecast, forecast_of_eirgrid):
    is_evening = real_wind.index.hour >= 18
    print()
    print("                    my model   eirgrid corrected")
    parts_of_day = {
        "all hours": is_evening | ~is_evening,
        "before 18:00": ~is_evening,
        "from 18:00": is_evening,
    }
    for name, hours in parts_of_day.items():
        miss_of_model = get_average_miss(real_wind[hours], forecast[hours])
        miss_of_eirgrid = get_average_miss(real_wind[hours], forecast_of_eirgrid[hours])
        print(f"{name:20} {miss_of_model:7.1f}   {miss_of_eirgrid:17.1f}")

    miss_of_model = get_miss_by_day(real_wind, forecast)
    miss_of_eirgrid = get_miss_by_day(real_wind, forecast_of_eirgrid)
    lead, lowest, highest = get_range_of_lead(miss_of_eirgrid, miss_of_model)
    print()
    print(f"my lead: {lead:.1f}. with other days it could be {lowest:.0f} to {highest:.0f}")
    if lowest > 0:
        print("model is really better")
    elif highest < 0:
        print("eirgrid is really better")
    else:
        print("0 is inside, so nobody has won yet")


if __name__ == "__main__":
    table = read_table()
    learning_days = get_learning_days(table)
    practice_days = get_practice_days(table)

    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment("wind")

    print()
    print("average miss on practice days, in megawatt")
    print()
    for name, (group_names, settings) in tries.items():
        miss, forecast = run_try(name, group_names, settings, learning_days, practice_days)
        bar = "█" * round((miss - 180) / 1.5)
        print(f"{name:20} {miss:5.1f}  {bar}")

    print("bars start at 180")
    forecast_of_eirgrid = eirgrid_corrected(learning_days, practice_days)
    compare_with_eirgrid(practice_days["real_wind"], forecast, forecast_of_eirgrid)
