"""
BMI Calculator (Python task 2 - advanced tier)

A small desktop app that:
  1. asks for a user name, weight (kg) and height (m)
  2. calculates the BMI and shows the health category in colour
  3. saves every result in an SQLite database
  4. draws a line chart of that user's BMI over time

Run it with:  python app.py
The checks live in checks.py:  python checks.py
"""

import math
import os
import sqlite3
from datetime import datetime

import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

# The database file sits next to this script.
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bmi_data.db")

# Colour per category, used for the result label.
COLOURS = {
    "Underweight": "#b8860b",   # dark yellow
    "Normal": "#1a7f37",        # green
    "Overweight": "#b8860b",    # dark yellow
    "Obese": "#c62828",         # red
}


# ----------------------------------------------------------------------
# 1. The maths (this part has no tkinter code, so checks.py can test it)
# ----------------------------------------------------------------------
def calculate_bmi(weight_kg, height_m):
    """BMI = weight / height squared."""
    return weight_kg / (height_m * height_m)


def get_category(bmi):
    """Turn a BMI number into a health category."""
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"


def check_inputs(weight_text, height_text):
    """
    Read the two text boxes and return (weight, height) as numbers.
    Raises ValueError with a friendly message if anything is wrong.
    """
    weight_text = weight_text.strip()
    height_text = height_text.strip()

    if weight_text == "":
        raise ValueError("Please enter your weight in kg.")
    if height_text == "":
        raise ValueError("Please enter your height in metres.")

    try:
        weight_kg = float(weight_text)
    except ValueError:
        raise ValueError("Weight must be a number, for example 70.")

    try:
        height_m = float(height_text)
    except ValueError:
        raise ValueError("Height must be a number, for example 1.75.")

    # "nan" and "inf" turn into floats without complaining, but they are
    # not real measurements, so reject them.
    if not math.isfinite(weight_kg) or not math.isfinite(height_m):
        raise ValueError("Please type real numbers, for example 70 and 1.75.")

    if weight_kg <= 0:
        raise ValueError("Weight must be more than 0.")
    if height_m <= 0:
        raise ValueError("Height must be more than 0.")

    # These limits catch typos like 700 kg or 17.5 m.
    if weight_kg > 400:
        raise ValueError("Weight looks too big. Use kg, for example 70.")
    if height_m > 2.5:
        raise ValueError("Height looks too big. Use metres, for example 1.75.")

    return weight_kg, height_m


# ----------------------------------------------------------------------
# 2. The database
# ----------------------------------------------------------------------
def get_connection():
    """Open the database file and return the connection."""
    return sqlite3.connect(DB_FILE)


def init_db():
    """Create the two tables if they do not exist yet."""
    conn = get_connection()
    with conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id   INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS records (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    INTEGER NOT NULL,
                weight_kg  REAL NOT NULL,
                height_m   REAL NOT NULL,
                bmi        REAL NOT NULL,
                category   TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
    conn.close()


def get_or_create_user(name):
    """Return the id for this name, creating the user if needed."""
    conn = get_connection()
    with conn:
        conn.execute("INSERT OR IGNORE INTO users (name) VALUES (?)", (name,))
    row = conn.execute("SELECT id FROM users WHERE name = ?", (name,)).fetchone()
    conn.close()
    return row[0]


def save_record(user_id, weight_kg, height_m, bmi, category):
    """Store one BMI result."""
    conn = get_connection()
    with conn:
        conn.execute(
            """INSERT INTO records (user_id, weight_kg, height_m, bmi, category, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, weight_kg, height_m, bmi, category, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
    conn.close()


def get_user_history(name):
    """Return a list of (created_at, bmi) for one user, oldest first."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT r.created_at, r.bmi
           FROM records r
           JOIN users u ON u.id = r.user_id
           WHERE u.name = ?
           ORDER BY r.id""",
        (name,),
    ).fetchall()
    conn.close()
    return rows


def get_all_user_names():
    """Used to fill the dropdown on the trend window."""
    conn = get_connection()
    rows = conn.execute("SELECT name FROM users ORDER BY name").fetchall()
    conn.close()
    return [row[0] for row in rows]


# ----------------------------------------------------------------------
# 3. The chart
# ----------------------------------------------------------------------
def show_trend(name):
    """Draw a line chart of this user's BMI over time."""
    rows = get_user_history(name)

    if len(rows) < 2:
        messagebox.showinfo(
            "Not enough data",
            "Save at least two results for this user to see a trend.",
        )
        return

    # matplotlib is imported here, not at the top, so the app
    # still starts quickly if you never open a chart.
    import matplotlib.pyplot as plt

    dates = [row[0] for row in rows]
    values = [row[1] for row in rows]

    plt.figure("BMI trend - " + name)
    plt.plot(dates, values, marker="o")
    plt.axhline(18.5, color="gray", linestyle="--", linewidth=1)
    plt.axhline(25, color="gray", linestyle="--", linewidth=1)
    plt.axhline(30, color="gray", linestyle="--", linewidth=1)
    plt.title("BMI trend for " + name)
    plt.xlabel("Date")
    plt.ylabel("BMI")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.show()


# ----------------------------------------------------------------------
# 4. The window
# ----------------------------------------------------------------------
def build_window():
    """Create the main window and all its widgets."""
    window = tk.Tk()
    window.title("BMI Calculator")
    window.geometry("460x600")
    window.resizable(False, False)

    tk.Label(window, text="BMI Calculator", font=("Segoe UI", 16, "bold")).pack(pady=(15, 5))
    tk.Label(window, text="Weight in kilograms, height in metres").pack(pady=(0, 15))

    # -- name --
    tk.Label(window, text="Your name").pack(anchor="w", padx=40)
    name_entry = tk.Entry(window, width=30)
    name_entry.pack(padx=40, pady=(0, 10))

    # -- weight --
    tk.Label(window, text="Weight (kg)").pack(anchor="w", padx=40)
    weight_entry = tk.Entry(window, width=30)
    weight_entry.pack(padx=40, pady=(0, 10))

    # -- height --
    tk.Label(window, text="Height (m)").pack(anchor="w", padx=40)
    height_entry = tk.Entry(window, width=30)
    height_entry.pack(padx=40, pady=(0, 15))

    # -- result area --
    result_label = tk.Label(window, text="", font=("Segoe UI", 13, "bold"))
    result_label.pack(pady=5)

    error_label = tk.Label(window, text="", fg="#c62828", wraplength=400, justify="center")
    error_label.pack(pady=2)

    # -- buttons --
    def on_calculate():
        result_label.config(text="")
        error_label.config(text="", fg="#c62828")

        name = name_entry.get().strip()
        if name == "":
            error_label.config(text="Please enter a name so your results can be saved.")
            return
        if len(name) > 80 or any(ord(c) < 32 or ord(c) == 127 for c in name):
            error_label.config(
                text="Name must be 80 characters or fewer and cannot contain control characters."
            )
            return

        try:
            weight_kg, height_m = check_inputs(weight_entry.get(), height_entry.get())
        except ValueError as error:
            error_label.config(text=str(error))
            return

        bmi = calculate_bmi(weight_kg, height_m)
        category = get_category(bmi)

        result_label.config(
            text="BMI %.2f  -  %s" % (bmi, category),
            fg=COLOURS[category],
        )

        try:
            user_id = get_or_create_user(name)
            save_record(user_id, weight_kg, height_m, bmi, category)
            error_label.config(text="Saved for " + name, fg="#1a7f37")
        except sqlite3.Error as error:
            error_label.config(text="Could not save to database: %s" % error)

    tk.Button(window, text="Calculate", width=20, command=on_calculate).pack(pady=(5, 10))

    # -- trend window --
    def on_view_trend():
        names = get_all_user_names()
        if not names:
            messagebox.showinfo("No data", "Save a result first.")
            return

        trend_window = tk.Toplevel(window)
        trend_window.title("View trend")
        trend_window.geometry("300x150")

        tk.Label(trend_window, text="Choose a user").pack(pady=10)
        chosen = tk.StringVar(value=names[0])
        ttk.Combobox(trend_window, textvariable=chosen, values=names, state="readonly").pack()

        def draw():
            show_trend(chosen.get())
            trend_window.destroy()

        tk.Button(trend_window, text="Show chart", command=draw).pack(pady=15)

    tk.Button(window, text="View trend", width=20, command=on_view_trend).pack()

    tk.Label(window, text="Data is saved in bmi_data.db next to this app",
             fg="gray", font=("Segoe UI", 8)).pack(side="bottom", pady=8)

    return window


def main():
    init_db()
    window = build_window()
    window.mainloop()


# This guard means checks.py can import the functions above
# without opening a window.
if __name__ == "__main__":
    main()
