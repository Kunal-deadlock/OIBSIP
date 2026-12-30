"""
checks.py - simple checks for the Weather App.

These use saved sample JSON (sample_current.json, sample_forecast.json),
so they work without an API key and without an internet connection.

Run it with:  python checks.py
"""

import json
import os

import app

HERE = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(HERE, "sample_current.json"), encoding="utf-8") as f:
    current_data = json.load(f)

with open(os.path.join(HERE, "sample_forecast.json"), encoding="utf-8") as f:
    forecast_data = json.load(f)

# ---- read_current -----------------------------------------------------
now = app.read_current(current_data, "metric")
assert now["city"] == "Pune"
assert now["temp"] == 27.4
assert now["humidity"] == 58
assert now["description"] == "scattered clouds"
assert now["icon"] == "03d"
assert now["wind"] == 3.1
assert now["unit_label"] == "C"
print("OK  read_current parses the current weather")

# ---- read_next_slots --------------------------------------------------
app.read_next_slots(forecast_data, 4)
slots = app.read_next_slots(forecast_data, 6)
assert len(slots) == 6, "should return six slots"
assert slots[0]["time"] == "2026-12-13 12:00:00"
assert slots[0]["temp"] == 28.1
assert slots[5]["time"] == "2026-12-14 03:00:00"
print("OK  read_next_slots returns the next six 3-hour slots")

# asking for more slots than exist must not crash
many = app.read_next_slots(forecast_data, 99)
assert len(many) == len(forecast_data["list"])
print("OK  read_next_slots handles a count bigger than the data")

# ---- read_daily: five days, with min and max --------------------------
days = app.read_daily(forecast_data)
assert len(days) == 3, "sample data covers 3 days"
assert days[0]["date"] == "2026-12-13"
assert days[0]["min"] == 23.1
assert days[0]["max"] == 29.9
print("OK  read_daily groups the forecast by day with min and max")

# ---- the unit switch --------------------------------------------------
now_f = app.read_current(current_data, "imperial")
assert now_f["unit_label"] == "F"
print("OK  the unit label follows the unit system")

# ---- friendly_error ---------------------------------------------------
assert "invalid api key" in app.friendly_error(401).lower()
assert "not found" in app.friendly_error(404).lower()
print("OK  friendly_error explains 401 and 404 in plain words")

# ---- chunks of the real API response can be missing -------------------
partial = {
    "name": "Nowhere",
    "main": {"temp": 5.0, "humidity": 90},
    "weather": [{"description": "fog", "icon": "50d"}],
    # no "wind" key at all
}
now_partial = app.read_current(partial, "metric")
assert now_partial["wind"] == 0.0, "a missing wind block should not crash"
print("OK  read_current survives a response with no wind block")

no_min_max = {
    "city": {"name": "Nowhere", "timezone": 0},
    "list": [
        {"dt_txt": "2026-12-13 12:00:00", "main": {"temp": 5.0}, "weather": [{"description": "fog", "icon": "50d"}]}
    ],
}
day = app.read_daily(no_min_max)[0]
assert day["min"] == 5.0 and day["max"] == 5.0, "missing min/max should fall back to temp"
print("OK  read_daily falls back to temp when min/max are absent")

# ---- times are shown in the city's time, not UTC ---------------------
# 1700000000 is 2023-11-14 22:13:20 UTC. India is +05:30, so the
# clock in the app should read 2023-11-15 03:43.
asia = {
    "city": {"name": "Pune", "timezone": 19800},
    "list": [
        {"dt": 1700000000, "main": {"temp": 20.0, "temp_min": 19.0, "temp_max": 21.0},
         "weather": [{"description": "clear sky", "icon": "01d"}]}
    ],
}
slot = app.read_next_slots(asia, 1)[0]
assert slot["time"].startswith("2023-11-15 03:43"), "got " + slot["time"]
assert app.read_daily(asia)[0]["date"] == "2023-11-15", "day should follow local time"
print("OK  forecast times and dates use the city's timezone")

# ---- never show more than five days ----------------------------------
six_days = {"city": {"timezone": 0}, "list": []}
for day_number in range(13, 19):
    six_days["list"].append({
        "dt_txt": "2026-12-%d 12:00:00" % day_number,
        "main": {"temp": 20.0, "temp_min": 19.0, "temp_max": 21.0},
        "weather": [{"description": "clear sky", "icon": "01d"}],
    })
assert len(app.read_daily(six_days)) == 5, "the panel says five days, so return five"
print("OK  read_daily returns at most five days")

print("\nALL CHECKS PASSED")
