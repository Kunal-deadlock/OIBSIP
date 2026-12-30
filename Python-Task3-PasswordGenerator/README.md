# Password Generator

A desktop app that builds strong random passwords and copies them to your clipboard
with one click.

Built for the Oasis Infobyte internship — Python Programming track, Task 3 (Advanced tier).

## Screenshots

| Start screen | Generated |
|---|---|
| ![start](screenshots/app_initial.png) | ![result](screenshots/app_result.png) |

![error state](screenshots/app_error.png)

## Features

- Choose the password length with a spinbox (12 to 64).
- Tick which character types to use: uppercase, lowercase, numbers, symbols.
- **At least two character types must be selected** — the app refuses to generate otherwise.
- Every generated password is guaranteed to contain at least one character from
  every type you ticked, because one character from each pool is picked first and the
  rest is shuffled.
- **Leave out look-alike characters** removes `0 O 1 l I`, which are the ones people
  misread.
- A strength label turns green, amber or red depending on length and variety.
- **Copy to clipboard** uses `pyperclip`; the password is also copied automatically when
  it is generated, and the clipboard is cleared after 30 seconds if it still holds that
  password.
- The last 5 passwords are listed on screen for this session only — nothing is written
  to disk.

## How to run

```bash
pip install -r requirements.txt
python app.py
```

## Checks

```bash
python checks.py
```

The checks generate 200 passwords and confirm the type guarantee, the look-alike
exclusion, the length rules and the two-type minimum.

## Why `secrets` and not `random`

`random` is predictable: if someone learns a few values it produces, they can work out
the rest. `secrets` asks the operating system for real randomness, so it is the module
the Python documentation recommends for passwords and tokens.

## Strength rules

| Label | Rule |
|---|---|
| Weak | under 12 characters, or fewer than 3 character types |
| Medium | 12+ characters and at least 3 types |
| Strong | 16+ characters and all 4 types |

These are the app's own simple rules, not an industry standard.

## Limitations

- The history is not saved anywhere, so closing the app forgets it. That is on purpose.
- Strength labels are a rough guide. Length is still the single biggest factor.
