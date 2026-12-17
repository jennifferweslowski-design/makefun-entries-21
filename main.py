"""The funniest one-line text a grandma would send."""

import os

MESSAGE = (
    "DEAR, YOUR GRANDPA SAYS HI. HE IS RIGHT HERE. "
    "HE SAYS HI AGAIN. LOVE, GRANDMA (THIS IS GRANDMA)"
)
MAX_CHARS = 120


def emit(text):
    if "\n" in text or text != text.strip():
        raise ValueError("must be one clean line")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"line is {len(text)} chars, cap is {MAX_CHARS}")
    folder = "/output"
    try:
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "entry.txt")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    except OSError:
        os.makedirs("output", exist_ok=True)
        with open(os.path.join("output", "entry.txt"), "w", encoding="utf-8") as fh:
            fh.write(text)


if __name__ == "__main__":
    emit(MESSAGE)
    print(MESSAGE)
