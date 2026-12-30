# OIBSIP — Oasis Infobyte Internship

Intern: **Kunal Sable**
Track: **Python Programming** (minimum 3 tasks — all 3 completed)

| Task | Folder | Tier | What it does |
|---|---|---|---|
| Task 2 | `Python-Task2-BMICalculator/` | Advanced | Desktop BMI calculator with SQLite history and a matplotlib trend chart |
| Task 3 | `Python-Task3-PasswordGenerator/` | Advanced | Secure password generator using `secrets`, with clipboard copy and strength meter |
| Task 4 | `Python-Task4-WeatherApp/` | Advanced | Live weather GUI using the free OpenWeatherMap API |

Each folder contains its own `README.md`, `requirements.txt`, `checks.py` and screenshots.

## Running any task

```bash
cd Python-Task2-BMICalculator
pip install -r requirements.txt
python app.py
```

Every task also has plain-assert checks that run without a GUI:

```bash
python checks.py
```

## Requirements

- Python 3.10 or newer (built and tested on Python 3.14)
- `tkinter` — included with the standard Windows and macOS Python installers
- Packages listed in each task's `requirements.txt`

## Notes

- Data Analytics tasks will be added in a later commit under `DataAnalytics-*` folders.
- The weather task needs a free OpenWeatherMap key in the `OWM_API_KEY`
  environment variable; `python app.py --sample` shows the interface without one.
