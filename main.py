"""Exactly three steps to rescue the top layer of scorched rice."""

import os

STEPS = [
    "1. Off the heat now, lid on, and do not stir or scrape.",
    "2. Spoon only the pale top rice into a clean bowl, stopping well above the dark layer.",
    "3. Lay a bread slice on top, lid on 5 minutes to soak up burnt smell, remove it, fluff gently.",
]
CAP = 280


def main():
    text = " ".join(STEPS)
    assert len(STEPS) == 3
    assert 1 <= len(text) <= CAP, len(text)
    done = False
    for folder in ("/output", "output"):
        try:
            os.makedirs(folder, exist_ok=True)
            with open(os.path.join(folder, "entry.txt"), "w", encoding="utf-8") as fh:
                fh.write(text)
            done = True
            break
        except OSError:
            pass
    if not done:
        raise SystemExit("could not write entry.txt")
    print(text)


if __name__ == "__main__":
    main()
