import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas
import requests

from days import get_average_miss
from live_wind import get_live_hours
from luck import get_range_of_lead

forecast_folder = Path("forecasts")
result_folder = Path("results")
score_file = Path("scores.csv")

forecast_names = ["my_forecast", "eirgrid", "eirgrid_corrected", "like_today"]
fewest_hours = 22
days_before_i_compare = 30
days_i_try_again = 14

# at 21:00 utc last complete hour of today is 20:00
last_known_hour = 20


def get_like_today(real_wind, hours):
    # hours 21, 22 and 23 of today are not over at 21:00, so take day before
    values = []
    for hour in hours:
        days_back = 1 if hour.hour <= last_known_hour else 2
        values.append(real_wind.get(hour - pandas.Timedelta(days=days_back)))
    return pandas.Series(values, index=hours, dtype=float)


def make_result(forecast, real_wind):
    result = forecast[["my_forecast", "eirgrid", "eirgrid_corrected"]].copy()
    result["like_today"] = get_like_today(real_wind, result.index)
    result.insert(0, "real_wind", real_wind.reindex(result.index))
    return result


def make_score(day, result):
    # every forecast is scored on same hours
    complete_hours = result.dropna()
    score = {"day": day, "hours": len(complete_hours)}
    score["real_wind"] = round(complete_hours["real_wind"].mean(), 1)
    for name in forecast_names:
        miss = get_average_miss(complete_hours["real_wind"], complete_hours[name])
        score[name + "_miss"] = round(miss, 1)
    too_high = (complete_hours["my_forecast"] - complete_hours["real_wind"]).mean()
    score["my_forecast_too_high"] = round(too_high, 1)
    return score


def show_scores(scores):
    print()
    print("average miss in megawatt")
    print()
    print("day          mine  eirgrid  corrected  like today")
    for number, score in scores.tail(10).iterrows():
        print(
            f"{score['day']}  {score['my_forecast_miss']:5,.0f}  {score['eirgrid_miss']:7,.0f}  "
            f"{score['eirgrid_corrected_miss']:9,.0f}  {score['like_today_miss']:10,.0f}"
        )
    averages = scores[[name + "_miss" for name in forecast_names]].mean()
    print()
    print(
        f"{len(scores):3} days     {averages.iloc[0]:5,.0f}  {averages.iloc[1]:7,.0f}  "
        f"{averages.iloc[2]:9,.0f}  {averages.iloc[3]:10,.0f}"
    )

    won = (scores["my_forecast_miss"] < scores["eirgrid_corrected_miss"]).sum()
    print(f"days when i was better than corrected eirgrid: {won} of {len(scores)}")
    if len(scores) < days_before_i_compare:
        print(f"too early to say who is better, i wait for {days_before_i_compare} days")
    else:
        lead, lowest, highest = get_range_of_lead(scores["eirgrid_corrected_miss"], scores["my_forecast_miss"])
        print(f"my lead: {lead:.1f}. with other days it could be {lowest:.0f} to {highest:.0f}")


if __name__ == "__main__":
    today = datetime.now(timezone.utc).date()
    scores = pandas.read_csv(score_file) if score_file.exists() else pandas.DataFrame({"day": []})
    days_with_score = set(scores["day"])

    for forecast_file in sorted(forecast_folder.glob("*.csv")):
        day_name = forecast_file.stem
        day = date.fromisoformat(day_name)
        if day >= today or day_name in days_with_score:
            continue
        if (today - day).days > days_i_try_again:
            continue

        try:
            real_wind = get_live_hours("WIND_ACTUAL", day - timedelta(days=2), day)
        except requests.RequestException as problem:
            print("eirgrid does not answer, i try again tomorrow:", problem)
            break

        forecast = pandas.read_csv(forecast_file, parse_dates=["hour_utc"]).set_index("hour_utc")
        result = make_result(forecast, real_wind)
        if len(result.dropna()) < fewest_hours:
            print(day_name, "is not complete, only", len(result.dropna()), "hours. i try again tomorrow")
            continue

        result_folder.mkdir(exist_ok=True)
        result.to_csv(result_folder / f"{day_name}.csv", date_format="%Y-%m-%d %H:%M")
        scores = pandas.concat([scores, pandas.DataFrame([make_score(day_name, result)])], ignore_index=True)
        print("scored", day_name)

    if len(scores) == 0:
        print("no finished day yet, nothing to score")
        sys.exit(0)
    scores = scores.sort_values("day")
    scores["hours"] = scores["hours"].astype(int)
    scores.to_csv(score_file, index=False)
    show_scores(scores)
