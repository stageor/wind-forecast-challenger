import numpy

from days import get_average_miss

number_of_draws = 3000


def get_miss_by_day(real_wind, forecast):
    miss = (real_wind - forecast).abs()
    return miss.groupby(real_wind.index.date).mean()


def get_range_of_lead(miss_by_day_of_other, miss_by_day_of_model):
    # what if other days had come? draw same number of days again and again, some come two times
    lead_by_day = (miss_by_day_of_other - miss_by_day_of_model).to_numpy()
    random_numbers = numpy.random.default_rng(1)

    all_leads = []
    for draw_number in range(number_of_draws):
        drawn_days = random_numbers.choice(lead_by_day, size=len(lead_by_day))
        all_leads.append(drawn_days.mean())

    # 95 of 100 draws are between these two numbers
    lowest, highest = numpy.percentile(all_leads, [2.5, 97.5])
    return lead_by_day.mean(), lowest, highest


def compare_with_eirgrid(real_wind, forecast, forecast_of_eirgrid):
    is_evening = real_wind.index.hour >= 18
    parts_of_day = {
        "all hours": is_evening | ~is_evening,
        "before 18:00": ~is_evening,
        "from 18:00": is_evening,
    }
    lines = ["", "                    my model   eirgrid corrected"]
    for name, hours in parts_of_day.items():
        miss_of_model = get_average_miss(real_wind[hours], forecast[hours])
        miss_of_eirgrid = get_average_miss(real_wind[hours], forecast_of_eirgrid[hours])
        lines.append(f"{name:20} {miss_of_model:7.1f}   {miss_of_eirgrid:17.1f}")

    miss_of_model = get_miss_by_day(real_wind, forecast)
    miss_of_eirgrid = get_miss_by_day(real_wind, forecast_of_eirgrid)
    lead, lowest, highest = get_range_of_lead(miss_of_eirgrid, miss_of_model)
    lines.append("")
    lines.append(f"my lead: {lead:.1f}. with other days it could be {lowest:.0f} to {highest:.0f}")
    if lowest > 0:
        lines.append("model is really better")
    elif highest < 0:
        lines.append("eirgrid is really better")
    else:
        lines.append("0 is inside, so nobody has won yet")
    return lines
