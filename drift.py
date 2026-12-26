# drift means: world changes, and model that was good becomes slowly bad

days_i_look_at = 14

# on practice days worst values were 108 and 1.27, look in try_checks.py. limits are a bit higher
most_too_high_or_low = 120
most_times_eirgrid = 1.4


def get_too_high(scores):
    return scores["my_forecast_too_high"].rolling(days_i_look_at).mean()


def get_times_eirgrid(scores):
    # 1.4 means: my miss is 1.4 times as big as miss of corrected eirgrid
    my_miss = scores["my_forecast_miss"].rolling(days_i_look_at).mean()
    eirgrid_miss = scores["eirgrid_corrected_miss"].rolling(days_i_look_at).mean()
    return my_miss / eirgrid_miss


def find_drift(scores):
    alarms = []
    if len(scores) < days_i_look_at:
        return alarms

    too_high = get_too_high(scores).iloc[-1]
    if too_high > most_too_high_or_low:
        alarms.append(f"forecast is too high, {too_high:.0f} megawatt on average in last {days_i_look_at} days")
    if too_high < -most_too_high_or_low:
        alarms.append(f"forecast is too low, {-too_high:.0f} megawatt on average in last {days_i_look_at} days")

    times_eirgrid = get_times_eirgrid(scores).iloc[-1]
    if times_eirgrid > most_times_eirgrid:
        alarms.append(f"my miss is {times_eirgrid:.1f} times as big as miss of corrected eirgrid")
    return alarms
