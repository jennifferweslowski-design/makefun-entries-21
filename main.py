"""An iced matcha latte recipe, weighed in grams."""

from pathlib import Path

RECIPE = (
    "Whisk 4g ceremonial matcha with 40g water at 75C in a W motion "
    "until glossy and lump-free. Fill a glass with 120g ice, add 160g "
    "cold milk and 12g honey syrup, then float the matcha slowly over "
    "the back of a spoon for clean layers, then stir once. Tip: water past 80C turns "
    "matcha bitter, and 4g to 200g liquid keeps it vivid, not milky."
)
MAX_CHARS = 500


def main() -> None:
    if not 1 <= len(RECIPE) <= MAX_CHARS:
        raise ValueError(len(RECIPE))
    written = False
    for folder in (Path("/output"), Path("output")):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "entry.txt").write_text(RECIPE, encoding="utf-8")
            written = True
            break
        except OSError:
            continue
    if not written:
        raise SystemExit("no output folder writable")
    print(RECIPE)


if __name__ == "__main__":
    main()
