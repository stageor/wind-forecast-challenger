# Wind Forecast Challenger

Every evening, this project will say how much electricity Ireland's wind farms make tomorrow, hour by hour. The forecast is saved here before the day starts. One day later it gets a public score, next to the forecast of EirGrid, the company that runs the Irish grid.

**This project is under construction.** The data part is ready. The models, the daily forecast and the live page come next.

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
```

`get_wind.py` takes about 5 minutes and `get_weather.py` up to an hour, because both ask slowly. If one stops, run it again. Finished parts stay.

`notes.md` tells what broke and how I fixed it.

## Credits

- Supported by EirGrid Group Data, used under the [EirGrid Group Open Data Licence](https://www.smartgriddashboard.com/all/open-data-license/). EirGrid has nothing to do with this project.
- Weather data by [Open-Meteo.com](https://open-meteo.com/), licence CC BY 4.0.
- Places of the wind farms from [Wikipedia](https://en.wikipedia.org/wiki/List_of_wind_farms_in_the_Republic_of_Ireland).
