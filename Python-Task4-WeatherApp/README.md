# Weather App

A desktop weather app that shows live conditions for any city using the free
OpenWeatherMap API.

Built for the Oasis Infobyte internship — Python Programming track, Task 4 (Advanced tier).

## Screenshots

| Live layout (offline preview data) | Error shown inside the app |
|---|---|
| ![preview](screenshots/app_preview.png) | ![error](screenshots/app_error.png) |

## Features

- Type a city and press **Get Weather**.
- Current temperature, condition, humidity and wind speed.
- Weather icons for the current condition, downloaded once and cached in `icons/`.
- **Next six 3-hour slots** panel.
- **Next 5 days** panel with each day's low and high.
- **°C / °F switch** that re-fetches in the chosen unit.
- Every failure is shown inside the window, never in the terminal:
  - no API key yet
  - invalid key (401)
  - city not found (404)
  - too many requests (429)
  - timeout
  - no internet

## How to run

1. Make a free account at https://openweathermap.org and copy your API key
   (Profile → My API keys).
2. Paste it into `API_KEY` at the top of `app.py`, or set an environment variable:

   ```bash
   set OWM_API_KEY=your_key_here
   ```

3. Install and run:

   ```bash
   pip install -r requirements.txt
   python app.py
   ```

New OpenWeatherMap keys can take up to two hours to activate. Until then the app
shows the "invalid API key" message, which is normal.

## Offline preview

```bash
python app.py --sample
```

This loads `sample_current.json` and `sample_forecast.json` so the interface can be seen
without a key. It is only a preview — real use needs the API.

## Checks

```bash
python checks.py
```

The checks read the two sample JSON files, so they run offline. They test the current
weather parser, the six-slot forecast, the daily grouping with min/max, the unit label
and the error messages.

## About the "hourly" forecast

The task card asks for an hourly panel. The free OpenWeatherMap tier provides the
5-day forecast in **3-hour steps**, not hourly, and the true hourly endpoint is part of
the paid One Call 3.0 product. So this app shows the next six 3-hour slots and labels
them as such. That is a limit of the free plan, not a bug, and it is stated on screen.

## Limitations

- Free tier: 60 calls per minute. The app makes 2 calls per refresh.
- Wind speed is shown in the unit that matches the temperature switch
  (metres per second for metric, miles per hour for imperial) as the API returns it.
- The five-day rows use the condition recorded for the first entry of each day.
- No geolocation — you type the city.
