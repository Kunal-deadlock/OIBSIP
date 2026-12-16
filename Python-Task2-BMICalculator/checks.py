"""
checks.py - simple checks for the BMI Calculator.

Run it with:  python checks.py
Every check is a plain assert. If nothing is printed except OK lines,
the logic is correct.
"""

import app

# ---- calculate_bmi ----------------------------------------------------
# 70 kg and 1.75 m should give about 22.86
result = app.calculate_bmi(70, 1.75)
assert round(result, 2) == 22.86, "70kg/1.75m should be 22.86"
print("OK  calculate_bmi(70, 1.75) =", round(result, 2))

# ---- get_category: the four boundaries --------------------------------
assert app.get_category(18.4) == "Underweight"
assert app.get_category(18.5) == "Normal"
assert app.get_category(24.9) == "Normal"
assert app.get_category(25.0) == "Overweight"
assert app.get_category(29.9) == "Overweight"
assert app.get_category(30.0) == "Obese"
print("OK  get_category covers all four bands at the boundaries")

# ---- check_inputs: bad input must raise ValueError --------------------
def must_reject(weight_text, height_text, why):
    try:
        app.check_inputs(weight_text, height_text)
    except ValueError:
        return
    raise AssertionError("should have rejected: " + why)

must_reject("", "1.75", "empty weight")
must_reject("abc", "1.75", "non-numeric weight")
must_reject("70", "", "empty height")
must_reject("70", "abc", "non-numeric height")
must_reject("0", "1.75", "zero weight")
must_reject("-5", "1.75", "negative weight")
must_reject("70", "0", "zero height")
must_reject("900", "1.75", "weight too big")
must_reject("70", "3.0", "height too big")
print("OK  check_inputs rejects empty, non-numeric and impossible values")

# ---- check_inputs: good input must come back as numbers ---------------
w, h = app.check_inputs("70", "1.75")
assert w == 70.0 and h == 1.75
print("OK  check_inputs returns (70.0, 1.75) for good input")

# ---- "nan" and "inf" are numbers to float(), but not to us -----------
must_reject("nan", "1.75", "NaN weight")
must_reject("inf", "1.75", "infinite weight")
must_reject("70", "nan", "NaN height")
print("OK  nan and inf are rejected, not treated as numbers")

print("\nALL CHECKS PASSED")
