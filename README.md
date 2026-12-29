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

## The problem in plain words

Electricity must be made at the same moment when it is used. When a lot of wind is coming, other power stations can make less. When the wind stops, they must be ready. So the people who run the grid need to know today how much wind power comes tomorrow.

Wind is not easy to guess. "Tomorrow is like today" misses by 778 megawatts on average, which is even worse than always saying the same average number. The wind does not remember yesterday.

This project makes its own forecast and puts it next to the one from EirGrid, in public. The important part is the order: first the forecast is saved, then the day happens, then the score is made. Nobody can change a forecast after seeing the answer, and a bad day stays on the page like a good one.

**A "miss"** is the distance between the forecast and the real wind power. If the forecast says 1,000 megawatts and the real number is 1,150, the miss is 150. A smaller number is better.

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

### What these numbers mean

- **Weather forecasts do most of the work.** A plain list of wind speeds, without any machine learning, already brings the miss from 778 down to 247. The model brings it from 247 to 176.
- **Beating the published number is not the same as beating EirGrid.** They answer a slightly different question, what the wind farms *could* make. That is why "EirGrid, corrected" is the fair line to compare with.
- **The model is not equally good all year.** In December it was often too low. The alarm below exists for exactly this.

## What happens every evening

Follow one forecast.

- **In the evening** the newest weather is ready. The program asks three weather services what wind they expect tomorrow at ten wind farms, from Kerry to Donegal.
- **The model turns wind into power.** This is not a straight line. With very little wind there is almost no power, then it climbs fast, and in strong wind it stays nearly the same. The model also knows the hour and the weekday.
- **The forecast is saved on GitHub**, with the time when it was made. In the same minute, the program saves what EirGrid says for the same day. So both are made on the same evening, and the comparison is fair.
- **The day happens.** Nobody can do anything now.
- **One evening later** the program gets the real wind power and writes down how far each forecast was away.

The first live day was 28 December 2026. The model missed by 231 megawatts, corrected EirGrid by 192 and EirGrid as published by 452. One day says nothing about who is better, but it is in `scores.csv` like every other day.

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

## Where this could be used

- **People who run a grid** need to know how much other power must be ready tomorrow.
- **Companies that sell wind power** promise it one day before. A wrong promise costs them money.
- **Any forecast that a company uses every day**, for example how many customers will come or how many parcels will arrive. The way of working is the same: save it before, score it after, compare it with something simple, and ring an alarm when it gets worse.

## The model

The forecast is the average of two parts:

- **Trees:** gradient boosting from scikit-learn, 600 small trees.
- **Network:** a team of five small neural networks from PyTorch, with two layers each.

Each part alone was weaker than both together, because they make different mistakes. The input is the wind at 10 wind farms from three weather services, the hour, the weekday and the day of the year.

### How the days were split

The days are cut in order of time, so the model never learns from a day that comes after the exam day.

| Part | Days | Used for |
|---|---|---|
| Learning | 8 March 2024 to 31 December 2025 | teaching the models |
| Practice | 1 January to 30 June 2026 | trying ideas, as often as I wanted |
| Exam | 1 July to 25 December 2026 | one time, at the end |

This was pushed to GitHub before the first model existed.

## The data

| What | From | How much |
|---|---|---|
| Real wind power, every 15 minutes | EirGrid Smart Grid Dashboard | since 1 March 2024 |
| EirGrid's own wind forecast | EirGrid Smart Grid Dashboard | since 1 March 2024 |
| Wind at 100 metres, forecasts of three weather services | Open-Meteo | since 8 March 2024, for 10 wind farms |

The model never sees the real weather of a day. It only gets what the weather services had said by 21:00 UTC on the evening before. Real weather would make the test look good, but nobody has it when the forecast is made.

EirGrid's old forecasts on its page were very probably updated four times a day, so they know more than a forecast from the evening before. Only the days that this project saves itself are a fair comparison.

## What I learned

- **The best idea was partly cheating.** I gave the model the wind of the hours around each hour, and the miss fell from 212 to 205. But for 23:00, one of these hours belongs to the next day, and its weather was made after my forecast. Without this small look into the future, it was 210. When one idea helps very much, I now look for a leak first.
- **Two different models are better than one good model.** On the practice days the trees missed by about 204 and the team of networks by about 206. Their average missed by about 198.
- **Count data that comes from others.** I asked for January and got 30 days, without any error or warning. Now the program counts the days in every answer.
- **"It works on my computer" is no test.** The first run on GitHub failed after one minute, because the saved model needed a package that only my computer had.
- **One lucky week is not proof.** For the first 30 live days, the page says that it is too early to know who is better.

The full story is in [notes.md](notes.md).

## What I would build next

- A start that does not depend on GitHub's timer. On the evening of 28 December 2026 the robot started too late, so 29 December has no forecast.
- A better look at December, when the model was too low. The reason may be that the grid stopped less wind, but this is not proven.
- After 30 live days, the first real answer to the question who is better.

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
