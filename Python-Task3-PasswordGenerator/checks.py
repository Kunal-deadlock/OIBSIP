"""
checks.py - simple checks for the Password Generator.

Run it with:  python checks.py
"""

import string

import app

# ---- length is respected ---------------------------------------------
for length in (8, 12, 20, 40):
    pw = app.generate_password(length, True, True, True, True)
    assert len(pw) == length, "length should be " + str(length) + " but got " + str(len(pw))
print("OK  generated passwords have the requested length")

# ---- one character from every selected type --------------------------
for _ in range(200):
    pw = app.generate_password(8, True, True, True, True)
    assert any(c in string.ascii_uppercase for c in pw), "missing uppercase"
    assert any(c in string.ascii_lowercase for c in pw), "missing lowercase"
    assert any(c in string.digits for c in pw), "missing digit"
    assert any(c in app.SYMBOLS for c in pw), "missing symbol"
print("OK  200 runs, every selected type appears at least once")

# ---- only the selected types appear ----------------------------------
pw = app.generate_password(20, False, True, True, False)
assert all(c in string.ascii_lowercase or c in string.digits for c in pw), "unselected type leaked in"
print("OK  unselected character types never appear")

# ---- ambiguous characters can be excluded ----------------------------
for _ in range(200):
    pw = app.generate_password(40, True, True, True, True, exclude_ambiguous=True)
    for bad in "0O1lI":
        assert bad not in pw, "ambiguous character " + bad + " should be excluded"
print("OK  0 O 1 l I never appear when the box is ticked")

# ---- two types minimum -----------------------------------------------
def must_reject(why, **kwargs):
    try:
        app.generate_password(**kwargs)
    except ValueError:
        return
    raise AssertionError("should have raised ValueError: " + why)

must_reject("only lowercase", length=12, use_upper=False, use_lower=True, use_digits=False, use_symbols=False)
must_reject("no types at all", length=12, use_upper=False, use_lower=False, use_digits=False, use_symbols=False)
must_reject("length too short", length=7, use_upper=True, use_lower=True, use_digits=False, use_symbols=False)
print("OK  fewer than two types, or a short length, raises ValueError")

# ---- strength labels --------------------------------------------------
assert app.get_strength("Ab3!Ab3!") == "Weak", "8 chars / 4 types should be Weak"
assert app.get_strength("Ab3!Ab3!Ab3!A") == "Medium", "13 chars / 4 types should be Medium"
assert app.get_strength("Ab3!Ab3!Ab3!Ab3!") == "Strong", "16 chars / 4 types should be Strong"
assert app.get_strength("abcdefghijklmnop") == "Weak", "16 chars but one type should be Weak"
print("OK  get_strength gives Weak / Medium / Strong correctly")

# ---- silly lengths are refused, not generated ------------------------
must_reject("length above 64", length=1000, use_upper=True, use_lower=True, use_digits=False, use_symbols=False)
print("OK  a length above 64 raises ValueError instead of freezing the app")

print("\nALL CHECKS PASSED")
