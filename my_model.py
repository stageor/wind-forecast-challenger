import pandas
from sklearn.ensemble import HistGradientBoostingRegressor

from columns import make_columns
from network import ask_team, train_team

all_groups = ["speeds", "directions", "clock", "averages", "same day"]

# many small steps, and each tree sees only 30 percent of columns
careful_settings = {
    "loss": "absolute_error",
    "learning_rate": 0.03,
    "max_iter": 600,
    "max_features": 0.3,
    "min_samples_leaf": 60,
    "l2_regularization": 5,
}


def train_my_model(days_to_learn):
    columns = make_columns(days_to_learn, all_groups)
    trees = HistGradientBoostingRegressor(random_state=1, **careful_settings)
    trees.fit(columns, days_to_learn["real_wind"])
    team = train_team(columns, days_to_learn["real_wind"])
    return {"trees": trees, "team": team}


def ask_my_model(my_model, days_to_forecast):
    columns = make_columns(days_to_forecast, all_groups)
    forecast_of_trees = pandas.Series(my_model["trees"].predict(columns), index=columns.index)
    forecast_of_team = ask_team(my_model["team"], columns)
    return (forecast_of_trees + forecast_of_team) / 2
