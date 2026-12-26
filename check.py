import json
from datetime import date, datetime, timezone
from pathlib import Path

import pandas

from challenger import compare_all_days, days_between_looks, has_challenger_won, make_looks
from drift import days_i_look_at, find_drift, get_times_eirgrid, get_too_high
from luck import get_range_of_lead
from score import days_before_i_compare

score_file = Path("scores.csv")
result_folder = Path("results")
forecast_folder = Path("forecasts")
challenger_file = Path("challenger_scores.csv")
health_file = Path("health.json")

# score of day comes one evening later. after 4 days something is wrong, after 14 days score.py gives up
days_i_wait_for_score = 4
days_until_i_give_up = 14


def find_days_without_score(days_with_forecast, days_with_score, today):
    late_days = []
    for day in days_with_forecast:
        age = (today - date.fromisoformat(day)).days
        if day not in days_with_score and days_i_wait_for_score < age <= days_until_i_give_up:
            late_days.append(day)
    return late_days


if __name__ == "__main__":
    today = datetime.now(timezone.utc).date()
    if score_file.exists():
        scores = pandas.read_csv(score_file)
    else:
        scores = pandas.DataFrame({"day": []})
    health = {"scored_days": len(scores), "alarms": find_drift(scores)}

    days_with_forecast = [file.stem for file in sorted(forecast_folder.glob("*.csv"))]
    late_days = find_days_without_score(days_with_forecast, set(scores["day"]), today)
    if len(late_days) > 0:
        health["alarms"].append("no score for " + ", ".join(late_days))

    print()
    if len(scores) < days_i_look_at:
        print(f"drift check: too early, i have {len(scores)} of {days_i_look_at} days")
    else:
        health["too_high"] = round(float(get_too_high(scores).iloc[-1]), 1)
        health["times_eirgrid"] = round(float(get_times_eirgrid(scores).iloc[-1]), 2)
        high_or_low = "high" if health["too_high"] >= 0 else "low"
        print(f"drift check: last {days_i_look_at} days, too {high_or_low} by {abs(health['too_high']):.0f} megawatt,")
        print(f"my miss is {health['times_eirgrid']:.2f} times miss of corrected eirgrid")

    # github shows lines with ::warning:: in yellow on page of run
    for alarm in health["alarms"]:
        print("::warning::" + alarm)
    if len(health["alarms"]) == 0:
        print("no alarm")

    # live page shows this lead
    if len(scores) >= days_before_i_compare:
        lead, lowest, highest = get_range_of_lead(scores["eirgrid_corrected_miss"], scores["my_forecast_miss"])
        health["my_lead"] = {
            "lead": round(float(lead), 1),
            "lowest": round(float(lowest), 1),
            "highest": round(float(highest), 1),
        }

    days = compare_all_days(result_folder)
    health["looks_at_challenger"] = make_looks(days)
    health["challenger_won"] = has_challenger_won(health["looks_at_challenger"])
    if len(days) > 0:
        days.to_csv(challenger_file, index=False)

    print()
    for look in health["looks_at_challenger"]:
        winner = "challenger wins this look" if look["challenger_won"] else "not proven"
        print(
            f"challenger after {look['days']} days: lead {look['lead']:.1f}, "
            f"range {look['lowest']:.0f} to {look['highest']:.0f}, {winner}"
        )
    if health["challenger_won"]:
        print("challenger won two looks one after other. time to make it champion")
    else:
        next_look = (len(days) // days_between_looks + 1) * days_between_looks
        print(f"champion stays. next look after {next_look} days, i have {len(days)}")

    health_file.write_text(json.dumps(health, indent=2) + "\n")
