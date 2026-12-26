from pathlib import Path

import joblib

from days import count_days, read_table
from my_model import train_my_model
from simple_rules import learn_eirgrid_list

model_file = Path("model/my_model.joblib")


if __name__ == "__main__":
    # exam is over, so now model may learn from all days
    table = read_table()
    print("model learns from", count_days(table), "days, this needs one minute or less")

    everything = {
        "my_model": train_my_model(table),
        "eirgrid_list": learn_eirgrid_list(table).to_dict(),
        "learned_from": str(table.index[0].date()),
        "learned_until": str(table.index[-1].date()),
    }
    model_file.parent.mkdir(exist_ok=True)
    joblib.dump(everything, model_file, compress=3)
    print(f"saved in {model_file}, {model_file.stat().st_size / 1_000_000:.1f} megabyte")
