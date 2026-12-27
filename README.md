# Wind Forecast Challenger

[![daily forecast](https://github.com/stageor/wind-forecast-challenger/actions/workflows/daily.yml/badge.svg)](https://github.com/stageor/wind-forecast-challenger/actions/workflows/daily.yml)

Every evening, this project says how much electricity Ireland's wind farms will make tomorrow, hour by hour. The forecast is saved here before the day starts. One day later it gets a public score, next to the forecast of EirGrid, the company that runs the Irish grid.

**[See it live](https://stageor.github.io/wind-forecast-challenger/)** | **[Result](#result-of-the-final-exam)** | **[What broke and how I fixed it](notes.md)**

<a href="https://stageor.github.io/wind-forecast-challenger/"><img src="docs/picture.png" width="760" alt="Wind power on 22 October 2026. My model missed by 185 megawatts on average, corrected EirGrid by 186 and EirGrid by 143"></a>

*One day of the exam, 22 October 2026. Grey is the real wind power, blue is my forecast. On this day EirGrid was closer than me.*

## In short

| Average miss on 178 days that no model had seen | Megawatts |
|---|---|
| Tomorrow is like today | 778 |
| EirGrid, as published | 221 |
| EirGrid, corrected | 185 |
| **This model** | **176** |

**Is it better than EirGrid? Not proven.** The lead over corrected EirGrid is 9 megawatts, and that can still be luck. The live days will show it.

### Built with

| Tool | What it does here |
|---|---|
| Python | the whole program |
| scikit-learn | 600 small decision trees |
| PyTorch | five small neural networks |
| pandas | cleans the wind and weather data |
| MLflow | keeps the list of all tries |
| GitHub Actions | makes, saves and scores the forecast every evening |
| pytest | 16 tests |

## Result of the final exam

178 days, from 1 July to 25 December 2026. No model saw them before. The rules were pushed before the exam ran, and it ran one time. `exam_result.txt` has the full output.

| Forecast | Average miss in megawatts |
|---|---|
| Tomorrow is like today | 778 |
| Always the average | 751 |
| List of wind speeds, no machine learning | 247 |
| EirGrid, as published | 221 |
| EirGrid, corrected | 185 |
| **This model** | **176** |

**Is it better than EirGrid? Not proven.** The lead is 9 megawatts, but with other days it could be anything from -3 to 21. Zero is inside this range, so it can be luck.

Two things make this comparison difficult:

- EirGrid forecasts what the wind farms could make. The real number is lower, because the grid cannot always take all the wind. "Corrected" means that this usual difference is taken out.
- On old days, EirGrid's page shows the newest version of its forecast. It knows newer weather than a forecast from the evening before.

## What happens every evening

```mermaid
flowchart LR
    A[Three weather services] --> B[forecast.py]
    B --> C[Forecast for tomorrow, saved on GitHub]
    C -->|one day later| D[score.py]
    E[Real wind power from EirGrid] --> D
    D --> F[check.py rings an alarm if the model gets worse]
    F --> G[Live page]
```

A robot on GitHub Actions runs `daily.py`. A forecast is saved only between 20:30 and midnight UTC, when the newest weather is ready. GitHub can start the robot hours late, so it gets seven starts each evening, and the first one after 20:30 saves the forecast. The program does three things:

1. `forecast.py` asks three weather services for tomorrow's wind and saves the forecast in `forecasts/`. A saved forecast is never changed. If an evening is missed, that day has no forecast.
2. `score.py` compares finished days with the real wind power. Every forecast is scored on the same hours. `scores.csv` has all days.
3. `check.py` looks for trouble and writes `health.json`, which the live page shows.

Two rules were on GitHub before the first live day:

- **Alarm:** it rings when the average of the last 14 days is more than 120 megawatts too high or too low, or when the model's miss is 1.4 times as big as the miss of corrected EirGrid. On the practice days it never rang. On the 178 exam days it would have rung on 24, most of them in December, when the model really was too low.
- **Challenger:** the average of the model and corrected EirGrid is tested on the same live days. It replaces the model only if it wins two checks one after the other, and there is one check every 30 days. With one win, a challenger that is no better would get in by luck in about 10 of 100 tries. With two wins, in about 5.

The robot only reports. Changing the model stays a decision for a person.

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

The tests need `pip install -r requirements-tries.txt`, then `python -m pytest`.

`get_wind.py` takes about 5 minutes and `get_weather.py` up to an hour, because both ask slowly. If one stops, run it again. Finished parts stay.

`simple_rules.py`, `first_model.py`, `tries.py` and `network_tries.py` show how the model grew. The last two need `requirements-tries.txt` too, because MLflow keeps the list of all tries. `try_checks.py` tries the alarm and the challenger rule on old days.

`notes.md` tells what broke and how I fixed it.

## Credits

- Supported by EirGrid Group Data, used under the [EirGrid Group Open Data Licence](https://www.smartgriddashboard.com/all/open-data-license/). EirGrid has nothing to do with this project.
- Weather data by [Open-Meteo.com](https://open-meteo.com/), licence CC BY 4.0.
- Places of the wind farms from [Wikipedia](https://en.wikipedia.org/wiki/List_of_wind_farms_in_the_Republic_of_Ireland).
