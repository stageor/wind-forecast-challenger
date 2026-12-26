# rules of challenger, written before first live day
#
# 1. champion is my model. challenger is average of my model and corrected eirgrid
# 2. both are scored on same live days and same hours
# 3. i look after 30 days, 60 days, 90 days and so on. who looks every day finds one lucky day
# 4. challenger wins one look when whole range of its lead is above 0
# 5. challenger becomes champion when it wins two looks one after other
# 6. robot only tells me. i change champion by hand

import pandas

from days import get_average_miss
from luck import get_range_of_lead

days_between_looks = 30


def make_challenger(my_forecast, eirgrid_corrected):
    return (my_forecast + eirgrid_corrected) / 2


def get_miss_of_both(day, result):
    complete_hours = result.dropna()
    real_wind = complete_hours["real_wind"]
    challenger = make_challenger(complete_hours["my_forecast"], complete_hours["eirgrid_corrected"])
    return {
        "day": day,
        "champion_miss": round(get_average_miss(real_wind, complete_hours["my_forecast"]), 1),
        "challenger_miss": round(get_average_miss(real_wind, challenger), 1),
    }


def compare_all_days(result_folder):
    rows = []
    for result_file in sorted(result_folder.glob("*.csv")):
        rows.append(get_miss_of_both(result_file.stem, pandas.read_csv(result_file)))
    return pandas.DataFrame(rows, columns=["day", "champion_miss", "challenger_miss"])


def make_looks(days):
    looks = []
    for number_of_days in range(days_between_looks, len(days) + 1, days_between_looks):
        first_days = days.iloc[:number_of_days]
        lead, lowest, highest = get_range_of_lead(first_days["champion_miss"], first_days["challenger_miss"])
        looks.append(
            {
                "days": number_of_days,
                "lead": round(float(lead), 1),
                "lowest": round(float(lowest), 1),
                "highest": round(float(highest), 1),
                "challenger_won": bool(lowest > 0),
            }
        )
    return looks


def has_challenger_won(looks):
    for number in range(1, len(looks)):
        if looks[number]["challenger_won"] and looks[number - 1]["challenger_won"]:
            return True
    return False
