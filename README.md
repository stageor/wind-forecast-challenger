# Wind Forecast Challenger

Every evening, this project will say how much electricity Ireland's wind farms make tomorrow, hour by hour. The forecast is saved here before the day starts. One day later it gets a public score, next to the forecast of EirGrid, the company that runs the Irish grid.

**This project is under construction.** The model is ready and has done its final exam. The daily run, the public score and the live page come next.

## Result of the final exam

178 days, from 1 July to 25 December 2026. No model saw them before. The rules were pushed before the exam ran, and it ran one time. `exam_result.txt` has the full output.

| Forecast | Average miss in megawatt |
|---|---|
| Tomorrow is like today | 778 |
| Always the average | 751 |
| List of wind speeds, no machine learning | 247 |
| EirGrid, as published | 221 |
| EirGrid, corrected | 185 |
| **This model** | **176** |

**Is it better than EirGrid? Not proven.** The lead is 9 megawatt, but with other days it could be anything from -3 to 21. Zero is inside this range, so it can be luck.

Two things make this comparison difficult:

- EirGrid forecasts what the wind farms could make. The real number is lower, because the grid can not always take all the wind. "Corrected" means that this usual difference is taken out.
- On old days, EirGrid's page shows the newest version of its forecast. It knows newer weather than a forecast from the evening before.

## The model

The forecast is the average of two parts:

- **Trees:** gradient boosting from scikit-learn, 600 small trees.
- **Network:** a team of five small neural networks from PyTorch, with two layers each.

Each part alone was weaker than both together, because they make different mistakes. The input is the wind at 10 wind farms from three weather services, the hour, the weekday and the day of the year.

## The data

| What | From | How much |
|---|---|---|
| Real wind power, every 15 minutes | EirGrid Smart Grid Dashboard | since 1 March 2024 |
| EirGrid's own wind forecast | EirGrid Smart Grid Dashboard | since 1 March 2024 |
| Wind at 100 metres, forecasts of three weather services | Open-Meteo | since 8 March 2024, for 10 wind farms |

The model never sees the real weather of a day. It only gets what the weather services had said by 21:00 UTC on the evening before. Real weather would make the test look good, but nobody has it when the forecast is made.

EirGrid's old forecasts on its page were very probably updated four times a day, so they know more than a forecast from the evening before. Only the days that this project saves itself are a fair comparison.

## Run it

You need Python 3.14.

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python get_wind.py
python clean_wind.py
python get_weather.py
python make_table.py
python train_for_real.py
python forecast.py
```

`get_wind.py` takes about 5 minutes and `get_weather.py` up to an hour, because both ask slowly. If one stops, run it again. Finished parts stay.

`simple_rules.py`, `first_model.py`, `tries.py` and `network_tries.py` show how the model grew. The last two also need `pip install -r requirements-tries.txt`, because MLflow keeps the list of all tries.

`notes.md` tells what broke and how I fixed it.

## Credits

- Supported by EirGrid Group Data, used under the [EirGrid Group Open Data Licence](https://www.smartgriddashboard.com/all/open-data-license/). EirGrid has nothing to do with this project.
- Weather data by [Open-Meteo.com](https://open-meteo.com/), licence CC BY 4.0.
- Places of the wind farms from [Wikipedia](https://en.wikipedia.org/wiki/List_of_wind_farms_in_the_Republic_of_Ireland).
