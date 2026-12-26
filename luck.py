import numpy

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
