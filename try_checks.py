# i try drift check and rule of challenger on old days, before they work on live days
import numpy
import pandas

from challenger import days_between_looks, has_challenger_won, make_challenger, make_looks
from days import get_average_miss, get_learning_days, get_practice_days, read_table
from drift import days_i_look_at, get_times_eirgrid, get_too_high, most_times_eirgrid, most_too_high_or_low
from luck import get_miss_by_day
from my_model import ask_my_model, train_my_model
from simple_rules import eirgrid_corrected

number_of_plays = 300
days_in_one_play = 180
days_in_one_block = 10


def make_old_days(real_wind, my_forecast, corrected):
    old_days = pandas.DataFrame({"real_wind": real_wind, "my_forecast": my_forecast})
    old_days["eirgrid_corrected"] = corrected
    return old_days.dropna()


def make_scores(old_days):
    too_high = old_days["my_forecast"] - old_days["real_wind"]
    return pandas.DataFrame(
        {
            "my_forecast_miss": get_miss_by_day(old_days["real_wind"], old_days["my_forecast"]),
            "eirgrid_corrected_miss": get_miss_by_day(old_days["real_wind"], old_days["eirgrid_corrected"]),
            "my_forecast_too_high": too_high.groupby(old_days.index.date).mean(),
        }
    )


def show_drift(name, scores):
    too_high = get_too_high(scores)
    times_eirgrid = get_times_eirgrid(scores)
    alarm = (too_high.abs() > most_too_high_or_low) | (times_eirgrid > most_times_eirgrid)
    print(f"{name:9}  {too_high.min():8.0f}  {too_high.max():9.0f}  {times_eirgrid.max():13.2f}  {alarm.sum():10}")
    return alarm[alarm].index


def show_challenger(name, old_days):
    challenger = make_challenger(old_days["my_forecast"], old_days["eirgrid_corrected"])
    miss_of_champion = get_average_miss(old_days["real_wind"], old_days["my_forecast"])
    miss_of_challenger = get_average_miss(old_days["real_wind"], challenger)
    print(f"{name:9}  {miss_of_champion:8.0f}  {miss_of_challenger:10.0f}")
    miss_by_day_of_champion = get_miss_by_day(old_days["real_wind"], old_days["my_forecast"])
    return miss_by_day_of_champion - get_miss_by_day(old_days["real_wind"], challenger)


def play_rule(lead_by_day):
    # i draw blocks of 10 days, because bad days often come together
    random_numbers = numpy.random.default_rng(1)
    wins_with_one_look = 0
    wins_with_two_looks = 0
    for play_number in range(number_of_plays):
        played_lead = []
        while len(played_lead) < days_in_one_play:
            first_day = random_numbers.integers(0, len(lead_by_day) - days_in_one_block + 1)
            played_lead.extend(lead_by_day[first_day : first_day + days_in_one_block])

        # rule needs only lead, so champion gets lead as miss and challenger gets 0
        days = pandas.DataFrame({"champion_miss": played_lead, "challenger_miss": 0.0})
        looks = make_looks(days)
        if any(look["challenger_won"] for look in looks):
            wins_with_one_look += 1
        if has_challenger_won(looks):
            wins_with_two_looks += 1
    return 100 * wins_with_one_look / number_of_plays, 100 * wins_with_two_looks / number_of_plays


if __name__ == "__main__":
    table = read_table()
    learning_days = get_learning_days(table)
    practice_table = get_practice_days(table)
    print("model learns from learning days, this needs one minute or less")
    my_model = train_my_model(learning_days)
    practice_days = make_old_days(
        practice_table["real_wind"],
        ask_my_model(my_model, practice_table),
        eirgrid_corrected(learning_days, practice_table),
    )
    exam = pandas.read_csv("data/exam_forecasts.csv", parse_dates=["hour_utc"]).set_index("hour_utc")
    exam_days = make_old_days(exam["real wind"], exam["my model"], exam["eirgrid corrected"])

    print()
    print(f"drift check, average of {days_i_look_at} days")
    print("           most low  most high  times eirgrid  alarm days")
    show_drift("practice", make_scores(practice_days))
    days_with_alarm = show_drift("exam", make_scores(exam_days))
    print("exam days with alarm:", ", ".join(f"{day:%d %b}" for day in days_with_alarm))

    # careful: on old days eirgrid had newer weather than me, so challenger looks better here than in real life
    print()
    print("average miss in megawatt")
    print("           champion  challenger")
    lead_on_practice_days = show_challenger("practice", practice_days)
    lead_on_exam_days = show_challenger("exam", exam_days)

    lead_by_day = pandas.concat([lead_on_practice_days, lead_on_exam_days]).to_numpy()
    print()
    print(f"i play rule {number_of_plays} times with {days_in_one_play} days, look every {days_between_looks} days")
    print("                             one win is enough  two wins one after other")
    one_look, two_looks = play_rule(lead_by_day)
    print(f"challenger is better         {one_look:16.0f}%  {two_looks:23.0f}%")
    one_look, two_looks = play_rule(lead_by_day - lead_by_day.mean())
    print(f"challenger is only as good   {one_look:16.0f}%  {two_looks:23.0f}%")
