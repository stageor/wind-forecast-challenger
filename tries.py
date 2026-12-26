import os

# mlflow sends usage numbers to its makers, i switch this off
os.environ["MLFLOW_DISABLE_TELEMETRY"] = "true"

import mlflow
from sklearn.ensemble import HistGradientBoostingRegressor

from columns import make_columns
from days import get_average_miss, get_learning_days, get_practice_days, read_table
from luck import compare_with_eirgrid
from my_model import all_groups, careful_settings
from simple_rules import eirgrid_corrected

normal_settings = {"learning_rate": 0.1, "max_iter": 100}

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
    for line in compare_with_eirgrid(practice_days["real_wind"], forecast, forecast_of_eirgrid):
        print(line)
