# rules of exam, written and pushed before first run
#
# 1. my model is try 9: average of trees and team of five networks, with same settings
# 2. it learns from all days before 1 july 2026, then it makes forecast for 178 exam days
# 3. opponent is corrected eirgrid, it is corrected with same days
# 4. score is average miss of all hours in megawatt
# 5. i only say "better than eirgrid" when whole range of lead is above 0
# 6. exam runs one time. whatever comes out goes on github

import sys
from pathlib import Path

import pandas

from days import count_days, get_average_miss, get_days_before_exam, get_exam_days, read_table
from luck import compare_with_eirgrid
from my_model import ask_my_model, train_my_model
from simple_rules import always_average, eirgrid_corrected, tomorrow_like_today, wind_list

result_file = Path("exam_result.txt")
forecast_file = Path("data/exam_forecasts.csv")


if __name__ == "__main__":
    if result_file.exists():
        print("exam is already done, look in", result_file)
        sys.exit(1)

    table = read_table()
    days_to_learn = get_days_before_exam(table)
    exam_days = get_exam_days(table)
    real_wind = exam_days["real_wind"]

    print("model learns now, this needs one minute or less")
    my_model = train_my_model(days_to_learn)

    forecasts = {
        "always average": always_average(days_to_learn, exam_days),
        "tomorrow like today": tomorrow_like_today(table, exam_days),
        "wind list": wind_list(days_to_learn, exam_days),
        "eirgrid": exam_days["eirgrid_newest"],
        "eirgrid corrected": eirgrid_corrected(days_to_learn, exam_days),
        "my model": ask_my_model(my_model, exam_days),
    }

    lines = ["", f"final exam, {count_days(exam_days)} days, {len(exam_days):,} hours, in megawatt", ""]
    lines.append("                      miss  too high")
    for name, forecast in forecasts.items():
        average_miss = get_average_miss(real_wind, forecast)
        too_high = (forecast - real_wind).mean()
        bar = "█" * round(average_miss / 25)
        lines.append(f"{name:20} {average_miss:5,.0f} {too_high:9,.0f}  {bar}")
    lines += compare_with_eirgrid(real_wind, forecasts["my model"], forecasts["eirgrid corrected"])

    print("\n".join(lines))
    result_file.write_text("\n".join(lines).strip() + "\n")

    all_forecasts = pandas.DataFrame(forecasts).round(1)
    all_forecasts.insert(0, "real wind", real_wind)
    all_forecasts.to_csv(forecast_file, date_format="%Y-%m-%d %H:%M")
