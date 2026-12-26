import os

# mlflow sends usage numbers to its makers, i switch this off
os.environ["MLFLOW_DISABLE_TELEMETRY"] = "true"

import mlflow
import pandas
from sklearn.ensemble import HistGradientBoostingRegressor

from columns import make_columns
from days import get_average_miss, get_learning_days, get_practice_days, read_table
from luck import compare_with_eirgrid
from my_model import all_groups, careful_settings
from network import ask_each_network, train_team
from simple_rules import eirgrid_corrected

if __name__ == "__main__":
    table = read_table()
    learning_days = get_learning_days(table)
    practice_days = get_practice_days(table)
    real_wind = practice_days["real_wind"]

    learning_columns = make_columns(learning_days, all_groups)
    practice_columns = make_columns(practice_days, all_groups)

    trees = HistGradientBoostingRegressor(random_state=1, **careful_settings)
    trees.fit(learning_columns, learning_days["real_wind"])
    forecast_of_trees = pandas.Series(trees.predict(practice_columns), index=practice_days.index)

    print("five networks learn now, this needs one minute or less")
    team = train_team(learning_columns, learning_days["real_wind"])
    forecasts_of_networks = ask_each_network(team, practice_columns)
    forecast_of_team = forecasts_of_networks.mean(axis=1)

    forecasts = {
        "6 trees": forecast_of_trees,
        "7 one network": forecasts_of_networks["network 1"],
        "8 team of five networks": forecast_of_team,
        "9 trees and team together": (forecast_of_trees + forecast_of_team) / 2,
    }

    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment("wind")
    print()
    print("average miss on practice days, in megawatt")
    print()
    for name, forecast in forecasts.items():
        miss = get_average_miss(real_wind, forecast)
        if name != "6 trees":
            with mlflow.start_run(run_name=name):
                mlflow.log_metric("miss_on_practice", miss)
        bar = "█" * round((miss - 180) / 1.5)
        print(f"{name:27} {miss:5.1f}  {bar}")
    print("bars start at 180")

    forecast_of_eirgrid = eirgrid_corrected(learning_days, practice_days)
    for line in compare_with_eirgrid(real_wind, forecasts["9 trees and team together"], forecast_of_eirgrid):
        print(line)
