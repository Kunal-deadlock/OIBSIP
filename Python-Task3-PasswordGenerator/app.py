"""
Password Generator (Python task 3 - advanced tier)

A small desktop app that makes strong random passwords.

  - you choose the length and which character types to use
  - you can leave out characters that look alike (0 O 1 l I)
  - the password is guaranteed to contain at least one character
    from every type you ticked
  - it is generated with the "secrets" module, not "random",
    so it is safe to use for real accounts
  - one click copies it to the clipboard

Run it with:  python app.py
The checks live in checks.py:  python checks.py
"""

import string

# A small, safe set of symbols. No spaces, no quotes.
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?/"

# Characters that are easy to confuse when you read a password out loud.
AMBIGUOUS = "0O1lI"

# The five passwords we keep on screen for this session only.
MAX_HISTORY = 5


# ----------------------------------------------------------------------
# 1. Making the password (no tkinter here, so checks.py can test it)
# ----------------------------------------------------------------------
def build_pools(use_upper, use_lower, use_digits, use_symbols, exclude_ambiguous):
    """
    Return a list of the character pools the user selected.
    Each pool is a string. Characters that look alike are removed
    from every pool when exclude_ambiguous is True.
    """
    upper = string.ascii_uppercase
    lower = string.ascii_lowercase
    digits = string.digits
    symbols = SYMBOLS

    if exclude_ambiguous:
        upper = "".join(c for c in upper if c not in AMBIGUOUS)
        lower = "".join(c for c in lower if c not in AMBIGUOUS)
        digits = "".join(c for c in digits if c not in AMBIGUOUS)
        symbols = "".join(c for c in symbols if c not in AMBIGUOUS)

    pools = []
    if use_upper:
        pools.append(upper)
    if use_lower:
        pools.append(lower)
    if use_digits:
        pools.append(digits)
    if use_symbols:
        pools.append(symbols)
    return pools


def generate_password(length, use_upper, use_lower, use_digits, use_symbols,
                      exclude_ambiguous=False):
    """
    Return a random password with the requested length.
    Raises ValueError if the length is under 12 or fewer than
    two character types were selected.
    """
    import secrets

    pools = build_pools(use_upper, use_lower, use_digits, use_symbols, exclude_ambiguous)

    if len(pools) < 2:
        raise ValueError("Choose at least two character types.")
    if length < 12:
        raise ValueError("The password must be at least 12 characters long.")
    if length > 64:
        raise ValueError("The longest password this app makes is 64 characters.")

    # Start with one character from every selected pool, so we can
    # promise the password really does contain each type.
    characters = [secrets.choice(pool) for pool in pools]

    # Fill the rest from all the pools added together.
    everything = "".join(pools)
    while len(characters) < length:
        characters.append(secrets.choice(everything))

    # Shuffle so the guaranteed characters are not always first.
    secrets.SystemRandom().shuffle(characters)

    return "".join(characters)


def get_strength(password):
    """
    Label a password Weak, Medium or Strong.
    Length matters most, then how many character types are present.
    """
    types = 0
    if any(c in string.ascii_uppercase for c in password):
        types += 1
    if any(c in string.ascii_lowercase for c in password):
        types += 1
    if any(c in string.digits for c in password):
        types += 1
    if any(c in SYMBOLS for c in password):
        types += 1

    if len(password) >= 16 and types == 4:
        return "Strong"
    if len(password) >= 12 and types >= 3:
        return "Medium"
    return "Weak"


# ----------------------------------------------------------------------
# 2. The window
# ----------------------------------------------------------------------
def build_window():
    """Create the main window and all its widgets."""
    import tkinter as tk
    from tkinter import messagebox

    window = tk.Tk()
    window.title("Password Generator")
    window.geometry("520x700")
    window.resizable(False, False)

    # session history lives here, in memory only
    history = []

    tk.Label(window, text="Password Generator", font=("Segoe UI", 16, "bold")).pack(pady=(15, 2))
    tk.Label(window, text="Made with the secrets module", fg="gray").pack(pady=(0, 12))

    # -- length --
    tk.Label(window, text="Length").pack(anchor="w", padx=40)
    length_box = tk.Spinbox(window, from_=12, to=64, width=10)
    length_box.delete(0, "end")
    length_box.insert(0, "16")
    length_box.pack(anchor="w", padx=40, pady=(0, 10))

    # -- character types --
    tk.Label(window, text="Use these characters").pack(anchor="w", padx=40)

    upper_var = tk.BooleanVar(value=True)
    lower_var = tk.BooleanVar(value=True)
    digit_var = tk.BooleanVar(value=True)
    symbol_var = tk.BooleanVar(value=True)
    ambiguous_var = tk.BooleanVar(value=False)

    tk.Checkbutton(window, text="Uppercase letters  (A-Z)", variable=upper_var).pack(anchor="w", padx=55)
    tk.Checkbutton(window, text="Lowercase letters  (a-z)", variable=lower_var).pack(anchor="w", padx=55)
    tk.Checkbutton(window, text="Numbers  (0-9)", variable=digit_var).pack(anchor="w", padx=55)
    tk.Checkbutton(window, text="Symbols  (!@#$...)", variable=symbol_var).pack(anchor="w", padx=55)
    tk.Checkbutton(window, text="Leave out look-alike characters  (0 O 1 l I)",
                   variable=ambiguous_var).pack(anchor="w", padx=55, pady=(6, 12))

    # -- the password itself --
    password_var = tk.StringVar()
    password_entry = tk.Entry(window, textvariable=password_var, font=("Consolas", 13),
                             justify="center", state="readonly")
    password_entry.pack(fill="x", padx=40, pady=(0, 6))

    strength_label = tk.Label(window, text="", font=("Segoe UI", 11, "bold"))
    strength_label.pack()

    message_label = tk.Label(window, text="", fg="#c62828", wraplength=430, justify="center")
    message_label.pack(pady=4)

    # -- history list --
    tk.Label(window, text="Last 5 passwords (this session only)").pack(anchor="w", padx=40, pady=(8, 2))
    history_box = tk.Listbox(window, height=4, font=("Consolas", 10))
    history_box.pack(fill="x", padx=40)

    def on_generate():
        message_label.config(text="", fg="#c62828")
        strength_label.config(text="")
        password_var.set("")

        try:
            length = int(length_box.get())
        except ValueError:
            message_label.config(text="Length must be a whole number, for example 16.")
            return

        try:
            password = generate_password(
                length,
                upper_var.get(),
                lower_var.get(),
                digit_var.get(),
                symbol_var.get(),
                ambiguous_var.get(),
            )
        except ValueError as error:
            message_label.config(text=str(error))
            return

        password_var.set(password)

        strength = get_strength(password)
        colours = {"Weak": "#c62828", "Medium": "#b8860b", "Strong": "#1a7f37"}
        strength_label.config(text="Strength: " + strength, fg=colours[strength])

        # copy straight away, so the user can paste it
        copied = copy_to_clipboard(password, messagebox)
        if copied:
            schedule_clipboard_clear(window, password)
            message_label.config(text="Copied to clipboard (clears in 30 seconds).", fg="#1a7f37")

        # remember it on screen (never on disk)
        history.insert(0, password)
        del history[MAX_HISTORY:]
        history_box.delete(0, "end")
        for old in history:
            history_box.insert("end", old)

    def on_copy():
        password = password_var.get()
        if password == "":
            message_label.config(text="Generate a password first.")
            return
        if copy_to_clipboard(password, messagebox):
            message_label.config(text="Copied to clipboard.", fg="#1a7f37")
        else:
            message_label.config(text="Could not copy. Select the text and press Ctrl+C.")

    tk.Button(window, text="Generate password", width=24, command=on_generate).pack(pady=(12, 4))
    tk.Button(window, text="Copy to clipboard", width=24, command=on_copy).pack()

    return window


def schedule_clipboard_clear(window, expected_text, delay_ms=30000):
    """Clear the clipboard after delay_ms if it still holds expected_text."""
    def clear():
        try:
            import pyperclip
            if pyperclip.paste() == expected_text:
                pyperclip.copy("")
        except Exception:
            pass

    window.after(delay_ms, clear)


def copy_to_clipboard(text, messagebox):
    """Try to copy text. Returns True on success."""
    try:
        import pyperclip
        pyperclip.copy(text)
        return True
    except Exception:
        messagebox.showinfo(
            "Clipboard not available",
            "pyperclip could not reach the clipboard on this system.\n"
            "You can still select the password and press Ctrl+C.",
        )
        return False


def main():
    window = build_window()
    window.mainloop()


# This guard lets checks.py import the functions without opening a window.
if __name__ == "__main__":
    main()
