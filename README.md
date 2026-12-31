# Wind Forecast Challenger

[![daily forecast](https://github.com/stageor/wind-forecast-challenger/actions/workflows/daily.yml/badge.svg)](https://github.com/stageor/wind-forecast-challenger/actions/workflows/daily.yml)

Every evening, this project says how much electricity Ireland's wind farms will make tomorrow, hour by hour. The forecast is saved here before the day starts. One day later it gets a public score, next to the forecast of EirGrid, the company that runs the Irish grid.

**[See it live](https://stageor.github.io/wind-forecast-challenger/)** | **[Result](#result-of-the-final-exam)** | **[What broke and how I fixed it](notes.md)**

<a href="https://stageor.github.io/wind-forecast-challenger/"><img src="docs/picture.png" width="760" alt="Wind power on 22 October 2026. My model missed by 185 megawatts on average, corrected EirGrid by 186 and EirGrid by 143"></a>

*One day of the exam, 22 October 2026. Grey is the real wind power, blue is my forecast. On this day EirGrid was closer than me.*

| | |
|---|---|
| **The project** | [In short](#in-short) · [The problem in plain words](#the-problem-in-plain-words) · [What happens every evening](#what-happens-every-evening) · [Result of the final exam](#result-of-the-final-exam) |
| **Thinking behind it** | [The model](#the-model) · [The data](#the-data) · [What I learned](#what-i-learned) · [Limits](#limits) · [What comes next](#what-comes-next) · [Where this could be used](#where-this-could-be-used) |
| **Try it and look inside** | [Run it](#run-it) · [Files that the robot writes](#files-that-the-robot-writes) · [What the tests check](#what-the-tests-check) · [Credits](#credits) |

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

## What happens every evening

Follow one forecast.

- **In the evening** the newest weather is ready. The program asks three weather services what wind they expect tomorrow at ten wind farms, from Kerry to Donegal.
- **The model turns wind into power.** This is not a straight line. With very little wind there is almost no power, then it climbs fast, and in strong wind it stays nearly the same. The model also knows the hour and the weekday.
- **The forecast is saved on GitHub**, with the time when it was made. In the same minute, the program saves what EirGrid says for the same day. So both are made on the same evening, and the comparison is fair.
- **The day happens.** Nobody can do anything now.
- **One evening later** the program gets the real wind power and writes down how far each forecast was away.

The first two live days, average miss in megawatts:

| Day | This model | EirGrid, corrected | EirGrid, as published | Tomorrow is like today |
|---|---|---|---|---|
| 28 December 2026 | 231 | **192** | 452 | 941 |
| 30 December 2026 | 226 | **142** | 637 | 381 |

Corrected EirGrid was closer on both days. Two days say little about who is better, but a bad start belongs here too. Every new day is added to [`scores.csv`](scores.csv).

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
- **Challenger:** the average of the model and corrected EirGrid is tested on the same live days. It replaces the model only if it wins two checks one after the other, and there is one check every 30 days. With one win, a challenger that is no better would get in by luck in about 10% of tries. With two wins, in about 5%.

The robot only reports. Changing the model stays a decision for a person.

## Result of the final exam

178 days, from 1 July to 25 December 2026. No model saw them before. The rules were pushed before the exam ran, and it ran once. `exam_result.txt` has the full output.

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

### Month by month

Average miss in megawatts. The lowest number of each month is bold.

| Month | This model | EirGrid, corrected | EirGrid, as published | List of wind speeds |
|---|---|---|---|---|
| July 2026 | **117** | 171 | 181 | 192 |
| August 2026 | 148 | 132 | **110** | 230 |
| September 2026 | **168** | 189 | 325 | 235 |
| October 2026 | 212 | **191** | 321 | 269 |
| November 2026 | **166** | 183 | 184 | 251 |
| December 2026, 25 days | 265 | 257 | **207** | 319 |

The model wins three months and loses three. Looking at single days, it was closer than corrected EirGrid on 96 of 178. This is why I say "not proven", also when the average looks good.

The time of the day matters too. Before 18:00 the model misses by 166 and corrected EirGrid by 184. From 18:00 it is 207 against 187. For these late hours the exam had to use older weather, see [What the model may know](#what-the-model-may-know).

<details>
<summary><b>How I know that it is not proven</b></summary>

178 days are only one sample. With other days, the result would be a little different. The program plays this through:

1. It takes the lead of the model on each of the 178 days.
2. It draws 178 days by chance. Some come twice, some never.
3. It writes down the average lead of these days, and does this 3,000 times.
4. It looks where 95% of these averages lie: between -3 and 21.

If zero were outside this range, I would say "better". This rule was on GitHub before the exam ran.

</details>

### What these numbers mean

- **Weather forecasts do most of the work.** A plain list of wind speeds, without any machine learning, already brings the miss from 778 down to 247. The model brings it from 247 to 176.
- **Beating the published number is not the same as beating EirGrid.** They answer a slightly different question, what the wind farms *could* make. That is why "EirGrid, corrected" is the fair line to compare with.
- **The model is not equally good all year.** In December it was often too low. The alarm in [What happens every evening](#what-happens-every-evening) exists for exactly this.

## The model

The forecast is the average of two parts:

- **Trees:** gradient boosting from scikit-learn, 600 small trees.
- **Network:** a team of five small neural networks from PyTorch, with two layers each.

Each part alone was weaker than both together, because they make different mistakes. The input is the wind at 10 wind farms from three weather services, the hour, the weekday and the day of the year.

### What goes into the model

<details>
<summary><b>See the 105 numbers</b></summary>

For each hour the model gets 105 numbers:

| Group | Numbers | What it is |
|---|---|---|
| Wind speed | 30 | 10 places, each from 3 weather services |
| Wind direction | 60 | the same, written as two numbers: how much from the north, how much from the east. 359 degrees and 1 degree are nearly the same wind, but as plain numbers they are far apart |
| Clock | 3 | hour, weekday, day of the year |
| Averages | 5 | average of each weather service, average of all, and how much they disagree |
| Same day | 7 | wind 1 and 3 hours before and after, and the average, strongest and weakest wind of the day |

The clock looks strange in a wind forecast. The wind does not know what day it is, but the grid does. At night and on weekends people need less electricity, so the grid can take less wind. This is my explanation for why it helped so much.

</details>

### How it got better, step by step

These are the practice days, January to June 2026. A lower number is better.

| Step | Average miss |
|---|---|
| Tomorrow is like today | 842 |
| Always the average | 792 |
| EirGrid, as published | 318 |
| List of wind speeds, no machine learning | 261 |
| Trees with 30 wind speeds | 234 |
| and wind direction | 229 |
| and the clock | 219 |
| and averages | 212 |
| *EirGrid, corrected* | *209* |
| and the whole day | 208 |
| Trees with more careful learning | 204 |
| **Trees and networks together** | **about 198** |

<details>
<summary><b>How the two parts are set up</b></summary>

| Trees | | Networks | |
|---|---|---|---|
| Number of trees | 600 | Number of networks | 5, the answer is their average |
| Learning rate | 0.03 | Layers | 128 and 64 neurons |
| Columns for each split | 30% | Switched off by chance while learning | 20% |
| Fewest rows in one leaf | 60 | Rounds of learning | 25 |
| Goal | smallest average miss | Goal | smallest average miss |

One network alone is partly luck. The same network with another start number missed by 208 or by 214. The average of five is much calmer.

</details>

### What "corrected" means

EirGrid says what the wind farms could make. The real number is usually lower. To make the comparison fair, the program puts EirGrid's old forecasts into groups of 250 megawatts and looks at how much wind power really came in each group. Then it uses this real number. It is a simple table, and it makes EirGrid's forecast much better, from 221 to 185. I could compare only with the 221, and my model would look much better than it is.

### How the days were split

<details>
<summary><b>See the three parts</b></summary>

The days are cut in order of time, so the model never learns from a day that comes after the exam day.

| Part | Days | Used for |
|---|---|---|
| Learning | 8 March 2024 to 31 December 2025 | teaching the models |
| Practice | 1 January to 30 June 2026 | trying ideas, as often as I wanted |
| Exam | 1 July to 25 December 2026 | once, at the end |

This was pushed to GitHub before the first model existed.

</details>

## The data

| What | From | How much |
|---|---|---|
| Real wind power, every 15 minutes | EirGrid Smart Grid Dashboard | since 1 March 2024 |
| EirGrid's own wind forecast | EirGrid Smart Grid Dashboard | since 1 March 2024 |
| Wind at 100 metres, forecasts of three weather services | Open-Meteo | since 8 March 2024, for 10 wind farms |

### What the model may know

The model never sees the real weather of a day. It only gets what the weather services had said by 21:00 UTC on the evening before. Real weather would make the test look good, but nobody has it when the forecast is made.

This needs care in the old data. The archive of weather forecasts says "1 day before" for every hour. For tomorrow at 23:00, this means today at 23:00, and that is two hours after my forecast. So the program uses a simple rule:

| Hour of tomorrow | Weather forecast that it uses |
|---|---|
| 00:00 to 17:00 | the one from 1 day before |
| 18:00 to 23:00 | the one from 2 days before |

The late hours get older weather because of this, and the model is worse there. It is the honest way. In the live forecast there is no such gap.

EirGrid's old forecasts on its page were very probably updated four times a day, so they know more than a forecast from the evening before. Only the days that this project saves itself are a fair comparison.

<details>
<summary><b>Cleaning the wind data</b></summary>

| Problem in the data | What the program does |
|---|---|
| In spring, one hour does not exist. In autumn, one hour comes twice | Everything is saved in UTC, which has no summer time. The double hour is removed, because nobody can say which one it is |
| On 1 May 2025 the number stood still at 145 for eight hours | The same number for two hours or longer is removed. The wind of a whole country is never that quiet |
| One of the four values of an hour is missing | The hour stays. If two are missing, it is removed |
| EirGrid's "month" is always the last 30 days | The program asks in blocks of 30 days and counts the days in every answer |

</details>

<details>
<summary><b>The ten places</b></summary>

| Place | Wind farm | Place | Wind farm |
|---|---|---|---|
| Kerry, south | Grousemount | Offaly | Mountlucas |
| Kerry, north | Cloghboola | Mayo | Oweninny |
| Cork | Boggeragh | Donegal | Meentycat |
| Tipperary | Garracummer | Sligo | Derrysallagh |
| Galway | Galway Wind Park | Wexford | Castledockrell |

These are real wind farms in nine counties. About 80% of Irish wind power stands in these counties.

</details>

## What I learned

- **The best idea was partly cheating.** I gave the model the wind of the hours around each hour, and the miss fell from 212 to 205. But for 23:00, one of these hours belongs to the next day, and its weather was made after my forecast. Without this small look into the future, it was 210. When one idea helps very much, I now look for a leak first.
- **Two different models are better than one good model.** On the practice days the trees missed by about 204 and the team of networks by about 206. Their average missed by about 198.
- **Count data that comes from others.** I asked for January and got 30 days, without any error or warning. Now the program counts the days in every answer.
- **"It works on my computer" is no test.** The first run on GitHub failed after one minute, because the saved model needed a package that only my computer had.
- **One lucky week is not proof.** For the first 30 live days, the page says that it is too early to know who is better.

The full story is in [notes.md](notes.md).

## Limits

- **It knows only wind and time.** If a wind farm is being repaired, or the grid has to stop a lot of wind, the model cannot see it.
- **It does not learn by itself.** The alarm says when it gets worse, but a person has to train it again.
- **Ten places stand for the whole country.** Wind that hits only the farms between them can be missed.
- **The old days are not a perfect comparison.** EirGrid's old forecasts knew newer weather. Only the live days are fair, and there are still very few of them.
- **An evening can be missed.** If GitHub starts too late, that day has no forecast. It is never added later.

## What comes next

- A start that does not depend on GitHub's timer. On the evening of 28 December 2026 the robot started too late, so 29 December has no forecast.
- A better look at December, when the model was too low. The reason may be that the grid stopped less wind, but this is not proven.
- After 30 live days, the first real answer to the question who is better.

## Where this could be used

- **People who run a grid** need to know how much other power must be ready tomorrow.
- **Companies that sell wind power** promise it one day before. A wrong promise costs them money.
- **Any forecast that a company uses every day**, for example how many customers will come or how many parcels will arrive. The way of working is the same: save it before, score it after, compare it with something simple, and ring an alarm when it gets worse.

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

<details>
<summary><b>What each file does</b></summary>

| File | What it does |
|---|---|
| `daily.py` | What the robot starts every evening: forecast, score, check |
| `forecast.py` | Asks for tomorrow's wind, makes the forecast and saves it |
| `score.py` | Compares finished days with the real wind power |
| `check.py`, `drift.py`, `challenger.py` | Alarms, and the rule for a new model |
| `get_wind.py`, `eirgrid.py`, `live_wind.py` | Get wind power from EirGrid, old days and new days |
| `get_weather.py` | Gets old weather forecasts from Open-Meteo |
| `clean_wind.py`, `make_table.py` | Clean the data and make one table for learning |
| `columns.py` | Makes the 105 numbers for each hour |
| `my_model.py`, `network.py` | The trees, the networks and their average |
| `train_for_real.py`, `model/` | Train the model for the live days, and the saved model |
| `simple_rules.py` | The simple ways that the model must beat |
| `first_model.py`, `tries.py`, `network_tries.py` | How the model grew |
| `exam.py`, `exam_result.txt` | The final exam and its rules |
| `days.py`, `luck.py` | How the days are split, and if a lead can be luck |
| `eirgrid_jumps.py`, `look_at_day.py`, `try_checks.py` | Small programs to look at the data and to try the alarms |
| `places.csv` | The ten wind farms |
| `docs/` | The live page |

</details>

## Files that the robot writes

Everything that the live page shows is a simple file in this repository, so anybody can check it.

| File | What is in it |
|---|---|
| `forecasts/2026-12-28.csv` | my forecast and EirGrid's for each hour, with the time when they were saved |
| `results/2026-12-28.csv` | the same hours, now with the real wind power |
| `scores.csv` | one line for each finished day, with the miss of every forecast |
| `challenger_scores.csv` | the model against the challenger |
| `health.json` | alarms and the current lead, for the live page |

This is how the first line of a saved forecast looks:

```
hour_utc,my_forecast,eirgrid,eirgrid_corrected,average_wind,made_at_utc
2026-12-28 00:00,2722.4,3440.2,2734.7,12.7,2026-12-27 21:35
```

The forecast is for 28 December, and it was made on 27 December at 21:35. The commit of the robot on GitHub shows the time too.

If a part fails, the rest goes on. The forecast is the most important step and runs first. If EirGrid does not send the real wind, the score waits for the next evening. After 4 days without a score an alarm rings, because a program that stops quietly is the worst kind of problem.

## What the tests check

<details>
<summary><b>See the tests</b></summary>

There are 16 tests with small data that I made up. I also broke the code in five ways on purpose, and each time a test turned red.

| About | Examples |
|---|---|
| Clean data | A stuck number is removed, but a short repeat stays. The double hour in autumn is removed |
| No look into the future | Late hours take older weather. No hour looks into the next day. "Like today" does not use hours after 21:00 |
| Fair score | Only hours count where every forecast is there |
| Alarm | It rings when the forecast is too low or much worse than EirGrid. It is quiet on normal days |
| Challenger | It needs two wins, one after the other |
| Time | A forecast is saved only between the new weather and midnight |

</details>

<details>
<summary><b>Words used here</b></summary>

| Word | What it means |
|---|---|
| Megawatt | How much electricity is made at one moment |
| Grid | All power lines of a country together. In Ireland, EirGrid runs it |
| UTC | World time, without summer and winter time |
| Gradient boosting | Many small decision trees, each one repairs mistakes of the ones before |
| Neural network | A model made of many small numbers that are changed step by step until the answers fit |
| Drift | The world changes, and a good model slowly becomes a bad one |
| Champion and challenger | The model that is in use, and the one that wants its place |

</details>

## Credits

- Supported by EirGrid Group Data, used under the [EirGrid Group Open Data Licence](https://www.smartgriddashboard.com/all/open-data-license/). EirGrid has nothing to do with this project.
- Weather data by [Open-Meteo.com](https://open-meteo.com/), licence CC BY 4.0.
- Places of the wind farms from [Wikipedia](https://en.wikipedia.org/wiki/List_of_wind_farms_in_the_Republic_of_Ireland).
