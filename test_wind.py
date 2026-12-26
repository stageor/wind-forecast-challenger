import pandas
import pytest

from clean_wind import add_world_time, make_hours, remove_stuck_values
from columns import get_same_day
from make_table import keep_only_what_i_could_know, model_names
from score import get_like_today, make_result, make_score


def make_raw_table(times, values):
    table = pandas.DataFrame({"time_ireland": pandas.to_datetime(times), "megawatt": values})
    table["megawatt"] = table["megawatt"].astype(float)
    return table


def test_stuck_number_goes_out():
    times = pandas.date_range("2026-01-10 00:00", periods=12, freq="15min")
    table = make_raw_table(times, [100, 110] + [145] * 8 + [150, 160])
    clean_table, stuck_rows = remove_stuck_values(table)
    assert len(stuck_rows) == 8
    assert clean_table["megawatt"].notna().sum() == 4


def test_short_repeat_stays():
    times = pandas.date_range("2026-01-10 00:00", periods=9, freq="15min")
    table = make_raw_table(times, [2] * 7 + [3, 4])
    clean_table, stuck_rows = remove_stuck_values(table)
    assert len(stuck_rows) == 0


def test_hour_with_two_missing_values_goes_out():
    times = pandas.date_range("2026-01-10 00:00", periods=8, freq="15min")
    table = make_raw_table(times, [100, 100, 104, None, 200, 200, None, None])
    hours = make_hours(add_world_time(table))
    assert len(hours) == 1
    assert hours.iloc[0] == pytest.approx(101.333, abs=0.01)


def test_summer_time_is_one_hour_away_from_utc():
    table = make_raw_table(["2026-07-01 13:00"], [100])
    assert add_world_time(table)["time_utc"].iloc[0].hour == 12


def test_double_hour_in_autumn_goes_out():
    table = make_raw_table(["2026-10-25 01:00", "2026-10-25 03:00"], [100, 200])
    world_time = add_world_time(table)["time_utc"]
    assert pandas.isna(world_time.iloc[0])
    assert world_time.iloc[1].hour == 3


def test_late_hours_take_older_weather():
    hours = pandas.date_range("2026-01-10", periods=24, freq="h")
    weather = pandas.DataFrame(index=hours)
    for model_name in model_names:
        for value_name in ["speed", "direction"]:
            weather[f"{model_name}_{value_name}_day1"] = 1.0
            weather[f"{model_name}_{value_name}_day2"] = 2.0
    known_weather = keep_only_what_i_could_know(weather, "cork")
    speeds = known_weather["cork_ecmwf_speed"]
    assert set(speeds[speeds.index.hour < 18]) == {1.0}
    assert set(speeds[speeds.index.hour >= 18]) == {2.0}


def test_no_hour_looks_into_next_day():
    # next day has very strong wind. if it is visible before midnight, there is leak
    hours = pandas.date_range("2026-01-10", periods=48, freq="h")
    speeds = [5.0] * 24 + [30.0] * 24
    rows = pandas.DataFrame({"cork_ecmwf_speed": speeds}, index=hours)
    first_day = get_same_day(rows).iloc[:24]
    assert first_day.max().max() == 5.0


def test_like_today_does_not_use_hours_after_21():
    hours = pandas.date_range("2026-01-08", periods=48, freq="h")
    real_wind = pandas.Series(range(48), index=hours, dtype=float)
    tomorrow = pandas.date_range("2026-01-10", periods=24, freq="h")
    like_today = get_like_today(real_wind, tomorrow)
    assert like_today.iloc[20] == 44
    assert like_today.iloc[21] == 21


def test_score_counts_only_hours_where_everything_is_there():
    hours = pandas.date_range("2026-01-10", periods=24, freq="h")
    all_hours = pandas.date_range("2026-01-08", periods=72, freq="h")
    real_wind = pandas.Series(1000.0, index=all_hours)
    real_wind = real_wind.drop(hours[5])
    forecast = pandas.DataFrame(
        {"my_forecast": 1100.0, "eirgrid": 1300.0, "eirgrid_corrected": 950.0}, index=hours
    )
    score = make_score("2026-01-10", make_result(forecast, real_wind))
    assert score["hours"] == 23
    assert score["my_forecast_miss"] == 100
    assert score["eirgrid_miss"] == 300
    assert score["eirgrid_corrected_miss"] == 50
    assert score["like_today_miss"] == 0
    assert score["my_forecast_too_high"] == 100
