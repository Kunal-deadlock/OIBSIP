# BMI Calculator

A simple desktop app that calculates your Body Mass Index (BMI), shows your
health category, saves each result, and charts your BMI over time.

Built for the Oasis Infobyte internship — Python Programming track, Task 2 (Advanced tier).

## Screenshots

| Start screen | Result saved |
|---|---|
| ![start](screenshots/app_initial.png) | ![result](screenshots/app_result.png) |

![error state](screenshots/app_error.png)

## Features

- Enter a name, weight in kilograms, and height in metres.
- View your BMI and colour-coded category:
  - green = Normal
  - amber = Underweight or Overweight
  - red = Obese
- Every result is saved in an SQLite database and remains available after you
  close the app.
- **View trend** draws a line chart of one user's BMI over time and marks the
  category thresholds (18.5, 25, and 30).
- Invalid input does not crash the app. Empty fields, non-numeric values, zero,
  negative numbers, and implausible measurements (such as 700 kg or 17.5 m)
  display a friendly error message.

## How to run

```bash
pip install -r requirements.txt
python app.py
```

The app creates `bmi_data.db` in the same folder the first time it starts.

## Checks

```bash
python checks.py
```

`checks.py` tests the calculations and input validation using plain `assert`
statements. It does not open a window.

## The formula

BMI = weight (kg) / height (m)²

| BMI | Category |
|---|---|
| below 18.5 | Underweight |
| 18.5 to 24.9 | Normal |
| 25 to 29.9 | Overweight |
| 30 and above | Obese |

## How the database works

Two tables:

- `users` — one row for each user name.
- `records` — one row for each calculation, linked to a user and timestamped.

## Limitations

- BMI is a rough guide. It does not account for muscle, bone density, age, or sex
  and is not medical advice.
- Heights are accepted in metres only (`1.75`, not `175`).
- Names are plain text and case-insensitive in the dropdown. However, "Kunal"
  and "kunal" are stored as separate users.
