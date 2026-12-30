"""
Weather App (Python task 4 - advanced tier)

A small desktop app that shows live weather from OpenWeatherMap.

  - type a city, press Get Weather
  - current temperature, humidity, condition and wind
  - the next six 3-hour slots (the free API gives 3-hour steps, not hourly)
  - a five day summary
  - a Celsius / Fahrenheit switch
  - weather icons downloaded once and cached in the icons folder

Before it can fetch real weather you need a free API key from
openweathermap.org. Set it as the environment variable OWM_API_KEY.

Run it with:        python app.py
Offline preview:    python app.py --sample
The checks live in: python checks.py
"""

import json
import os
import re
import sys

# ----------------------------------------------------------------------
# 1. Settings
# ----------------------------------------------------------------------
BASE_URL = "https://api.openweathermap.org/data/2.5/"
ICON_URL = "https://openweathermap.org/img/wn/%s@2x.png"

HERE = os.path.dirname(os.path.abspath(__file__))
ICON_DIR = os.path.join(HERE, "icons")
ICON_CODE_RE = re.compile(r"^[0-9]{2}[dn]$")
MAX_ICON_BYTES = 2 * 1024 * 1024  # 2 MB

# Keeps the icon images alive while the window is open.
icon_images = {}


def get_api_key():
    """Return the API key from the environment only."""
    key = os.environ.get("OWM_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "No API key found. Set the OWM_API_KEY environment variable, "
            "or run: python app.py --sample"
        )
    return key


# ----------------------------------------------------------------------
# 2. Reading the JSON (no tkinter here, so checks.py can test it)
# ----------------------------------------------------------------------
def read_current(data, units):
    """Turn the current-weather JSON into a small dictionary we can show."""
    unit_label = "C" if units == "metric" else "F"

    # .get() everywhere: a real reply can be missing a section.
    main = data.get("main", {})
    if not isinstance(main, dict):
        main = {}
    wind = data.get("wind", {})
    if not isinstance(wind, dict):
        wind = {}
    weather = data.get("weather")
    if not isinstance(weather, list) or not weather or not isinstance(weather[0], dict):
        weather = [{}]

    return {
        "city": data.get("name", ""),
        "temp": main.get("temp", 0.0),
        "humidity": main.get("humidity", 0),
        "description": weather[0].get("description", ""),
        "icon": weather[0].get("icon", ""),
        "wind": wind.get("speed", 0.0),
        "unit_label": unit_label,
    }


def local_time(item, offset_seconds):
    """
    Return the date and time of one forecast entry as the city sees it.
    The API sends UTC, either as an epoch ("dt") or as text ("dt_txt"),
    and the city's offset from UTC is given in seconds.
    """
    from datetime import datetime, timedelta, timezone

    if not isinstance(item, dict):
        raise ValueError("forecast item is not an object")
    if "dt" in item:
        # epoch seconds -> UTC datetime -> add the city's offset
        moment = datetime.fromtimestamp(item["dt"], tz=timezone.utc).replace(tzinfo=None)
    else:
        moment = datetime.strptime(item["dt_txt"], "%Y-%m-%d %H:%M:%S")

    return moment + timedelta(seconds=offset_seconds)


def read_next_slots(data, count):
    """
    Return the next `count` entries of the 3-hour forecast.
    If the API has fewer entries than we asked for, return what exists.
    """
    offset = data.get("city", {}).get("timezone", 0)
    slots = []
    raw_list = data.get("list", [])
    if not isinstance(raw_list, list):
        raw_list = []
    for item in raw_list[:count]:
        if not isinstance(item, dict):
            raise ValueError("forecast item is not an object")
        when = local_time(item, offset)
        main = item.get("main", {})
        if not isinstance(main, dict):
            main = {}
        weather = item.get("weather")
        if not isinstance(weather, list) or not weather or not isinstance(weather[0], dict):
            weather = [{}]
        slots.append({
            "time": when.strftime("%Y-%m-%d %H:%M:%S"),
            "clock": when.strftime("%H:%M"),
            "temp": main.get("temp", 0.0),
            "description": weather[0].get("description", ""),
            "icon": weather[0].get("icon", ""),
        })
    return slots


def read_daily(data):
    """
    Group the 3-hour forecast into one row per day, in the city's time.
    Each row has the lowest and highest temperature of that day.
    Only five days are returned, because that is what the panel shows.
    """
    offset = data.get("city", {}).get("timezone", 0)
    days = {}
    raw_list = data.get("list", [])
    if not isinstance(raw_list, list):
        raw_list = []
    for item in raw_list:
        if not isinstance(item, dict):
            raise ValueError("forecast item is not an object")
        when = local_time(item, offset)
        date = when.strftime("%Y-%m-%d")

        main = item.get("main", {})
        if not isinstance(main, dict):
            main = {}
        temp = main.get("temp", 0.0)
        temp_min = main.get("temp_min", temp)   # some replies leave these out
        temp_max = main.get("temp_max", temp)
        weather = item.get("weather")
        if not isinstance(weather, list) or not weather or not isinstance(weather[0], dict):
            weather = [{}]

        if date not in days:
            days[date] = {
                "date": date,
                "min": temp_min,
                "max": temp_max,
                "description": weather[0].get("description", ""),
                "icon": weather[0].get("icon", ""),
            }
        else:
            days[date]["min"] = min(days[date]["min"], temp_min)
            days[date]["max"] = max(days[date]["max"], temp_max)

    # A dict keeps the order it was filled in, which is already by date.
    return list(days.values())[:5]


def friendly_error(status):
    """Turn an HTTP status code into a sentence a person can act on."""
    if status == 401:
        return ("Invalid API key. New keys can take up to two hours to activate. "
                "Check the key and try again later.")
    if status == 404:
        return "City not found. Check the spelling and try again."
    if status == 429:
        return "Too many requests. The free plan allows 60 calls per minute."
    return "Something went wrong (HTTP %s)." % status


# ----------------------------------------------------------------------
# 3. Talking to OpenWeatherMap
# ----------------------------------------------------------------------
def fetch_weather(city, units):
    """
    Ask OpenWeatherMap for the current weather and the forecast.
    Returns (current_data, forecast_data).
    Raises RuntimeError with a friendly message if anything fails.
    """
    import requests

    key = get_api_key()

    common = {"q": city, "appid": key, "units": units}

    try:
        current_response = requests.get(BASE_URL + "weather", params=common, timeout=10)
        forecast_response = requests.get(BASE_URL + "forecast", params=common, timeout=10)
    except requests.exceptions.Timeout:
        raise RuntimeError("The weather service took too long to answer. Try again.")
    except requests.exceptions.RequestException:
        raise RuntimeError("Could not reach the weather service. "
                           "Check your internet connection and try again.")

    if current_response.status_code != 200:
        raise RuntimeError(friendly_error(current_response.status_code))
    if forecast_response.status_code != 200:
        raise RuntimeError(friendly_error(forecast_response.status_code))

    try:
        return current_response.json(), forecast_response.json()
    except ValueError:
        raise RuntimeError("The weather service sent a reply we could not read. Try again.")


# ----------------------------------------------------------------------
# 4. Icons
# ----------------------------------------------------------------------
def load_icon(icon_code):
    """Download an icon once, cache it, and return it as a tkinter image."""
    from PIL import Image, ImageTk

    if not isinstance(icon_code, str) or not ICON_CODE_RE.fullmatch(icon_code):
        return None

    path = ""

    try:
        os.makedirs(ICON_DIR, exist_ok=True)
        path = os.path.join(ICON_DIR, icon_code + ".png")
        resolved = os.path.realpath(path)
        icon_root = os.path.realpath(ICON_DIR)
        if os.path.commonpath([icon_root, resolved]) != icon_root:
            return None

        # An empty or zero-byte file means an earlier download failed.
        if os.path.exists(path) and os.path.getsize(path) == 0:
            os.remove(path)

        if not os.path.exists(path):
            import requests
            response = requests.get(ICON_URL % icon_code, timeout=10)
            if response.status_code != 200 or len(response.content) > MAX_ICON_BYTES:
                return None
            with open(path, "wb") as file:
                file.write(response.content)

        image = Image.open(path)
        photo = ImageTk.PhotoImage(image)
        icon_images[icon_code] = photo   # keep a reference
        return photo
    except Exception:
        return None


# ----------------------------------------------------------------------
# 5. The window
# ----------------------------------------------------------------------
def build_window():
    """Create the main window and all its widgets."""
    import tkinter as tk

    window = tk.Tk()
    window.title("Weather App")
    window.geometry("560x580")
    window.resizable(False, False)

    units = {"value": "metric"}   # metric = Celsius, imperial = Fahrenheit

    # -- top bar ---------------------------------------------------------
    top = tk.Frame(window)
    top.pack(fill="x", padx=20, pady=15)

    tk.Label(top, text="City").pack(side="left")
    city_entry = tk.Entry(top, width=24)
    city_entry.pack(side="left", padx=(8, 12))
    city_entry.insert(0, "Pune")

    unit_var = tk.StringVar(value="C")

    def on_unit_change():
        units["value"] = "metric" if unit_var.get() == "C" else "imperial"
        if city_entry.get().strip() != "":
            on_get_weather()

    tk.Radiobutton(top, text="°C", variable=unit_var, value="C",
                   command=on_unit_change).pack(side="left")
    tk.Radiobutton(top, text="°F", variable=unit_var, value="F",
                   command=on_unit_change).pack(side="left")

    tk.Button(top, text="Get Weather", command=lambda: on_get_weather()).pack(side="left", padx=10)

    # -- current weather panel -------------------------------------------
    current_frame = tk.Frame(window, bg="#eef4fb", height=170)
    current_frame.pack(fill="x", padx=20, pady=(0, 12))
    current_frame.pack_propagate(False)

    icon_label = tk.Label(current_frame, bg="#eef4fb")
    icon_label.pack(side="left", padx=(15, 5))

    text_frame = tk.Frame(current_frame, bg="#eef4fb")
    text_frame.pack(side="left", anchor="w")

    city_label = tk.Label(text_frame, text="Search a city", font=("Segoe UI", 15, "bold"), bg="#eef4fb")
    city_label.pack(anchor="w")

    temp_label = tk.Label(text_frame, text="", font=("Segoe UI", 26, "bold"), bg="#eef4fb")
    temp_label.pack(anchor="w")

    detail_label = tk.Label(text_frame, text="", bg="#eef4fb", justify="left")
    detail_label.pack(anchor="w")

    # -- next six slots ---------------------------------------------------
    tk.Label(window, text="Next 6 slots (3-hour steps, the free API limit)",
             font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=20)

    slots_frame = tk.Frame(window)
    slots_frame.pack(fill="x", padx=20, pady=(4, 12))

    # -- five day summary -------------------------------------------------
    tk.Label(window, text="Next 5 days", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=20)

    days_frame = tk.Frame(window)
    days_frame.pack(fill="x", padx=20)

    status_label = tk.Label(window, text="", fg="#c62828", wraplength=500, justify="center")
    status_label.pack(pady=10)

    # -- actions ----------------------------------------------------------
    def clear(frame):
        for child in frame.winfo_children():
            child.destroy()

    def show_current(current):
        city_label.config(text=current["city"])
        temp_label.config(text="%.1f °%s" % (current["temp"], current["unit_label"]))
        detail_label.config(text="%s\nHumidity %d%%\nWind %.1f" % (
            current["description"].capitalize(),
            current["humidity"],
            current["wind"],
        ))

        photo = load_icon(current["icon"])
        if photo is not None:
            icon_label.config(image=photo)

    def show_slots(slots):
        clear(slots_frame)
        for slot in slots:
            box = tk.Frame(slots_frame, bd=1, relief="solid", padx=6, pady=4)
            box.pack(side="left", padx=(0, 5))
            tk.Label(box, text=slot["clock"], font=("Segoe UI", 9, "bold")).pack()
            tk.Label(box, text="%.0f°" % slot["temp"]).pack()

    def show_days(days):
        clear(days_frame)
        for day in days:
            row = tk.Frame(days_frame)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=day["date"], width=12, anchor="w").pack(side="left")
            tk.Label(row, text=day["description"].capitalize(), width=20, anchor="w").pack(side="left")
            tk.Label(row, text="%0.1f° / %0.1f°" % (day["min"], day["max"]),
                     width=14, anchor="e").pack(side="right")

    def on_get_weather():
        status_label.config(text="")
        city = city_entry.get().strip()

        if city == "":
            status_label.config(text="Please type a city name first.")
            return

        try:
            current_data, forecast_data = fetch_weather(city, units["value"])
            current = read_current(current_data, units["value"])
            slots = read_next_slots(forecast_data, 6)
            days = read_daily(forecast_data)
        except RuntimeError as error:
            status_label.config(text=str(error))
            return
        except (KeyError, IndexError, TypeError, ValueError, AttributeError,
                OverflowError, OSError):
            # A reply we did not expect must still be a message, not a crash.
            status_label.config(text="The weather service sent a reply we could not read. "
                                     "Try again in a moment.")
            return

        show_current(current)
        show_slots(slots)
        show_days(days)

    # -- offline preview ---------------------------------------------------
    if "--sample" in sys.argv:
        def load_sample():
            try:
                with open(os.path.join(HERE, "sample_current.json"), encoding="utf-8") as file:
                    current_data = json.load(file)
                with open(os.path.join(HERE, "sample_forecast.json"), encoding="utf-8") as file:
                    forecast_data = json.load(file)
            except (OSError, ValueError):
                status_label.config(text="The sample files are missing or unreadable.")
                return

            if units["value"] == "imperial":
                # the sample files are in Celsius, so convert for the F view
                current_data["main"]["temp"] = current_data["main"]["temp"] * 9 / 5 + 32
                for item in forecast_data["list"]:
                    item["main"]["temp"] = item["main"]["temp"] * 9 / 5 + 32
                    item["main"]["temp_min"] = item["main"]["temp_min"] * 9 / 5 + 32
                    item["main"]["temp_max"] = item["main"]["temp_max"] * 9 / 5 + 32

            show_current(read_current(current_data, units["value"]))
            show_slots(read_next_slots(forecast_data, 6))
            show_days(read_daily(forecast_data))
            status_label.config(text="Offline preview using sample data", fg="gray")

        # replace the real fetch during the preview
        def on_get_weather():
            load_sample()

        window.after(300, load_sample)

    tk.Label(window, text="Weather data by OpenWeatherMap (free tier)",
             fg="gray", font=("Segoe UI", 8)).pack(side="bottom", pady=6)

    return window


def main():
    window = build_window()
    window.mainloop()


# This guard lets checks.py import the functions without opening a window.
if __name__ == "__main__":
    main()
