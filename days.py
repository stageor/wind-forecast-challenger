import pandas

# learning: model learns from these days
# practice: i try ideas here, as often as i want
# exam: model sees these days only one time, at end
first_practice_day = "2026-01-01"
first_exam_day = "2026-07-01"
last_exam_day = "2026-12-25"


def read_table():
    return pandas.read_csv("data/table.csv", parse_dates=["hour_utc"]).set_index("hour_utc")


def get_learning_days(table):
    return table[table.index < first_practice_day]


def get_practice_days(table):
    return table[(table.index >= first_practice_day) & (table.index < first_exam_day)]


def count_days(rows):
    return len(set(rows.index.date))


def get_average_miss(real_wind, forecast):
    return (real_wind - forecast).abs().mean()
