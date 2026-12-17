"""A 140-character confession from an over-eager cron job."""

from pathlib import Path

CONFESSION = (
    "In my defense, '* * * * *' is just monthly with enthusiasm; "
    "I have now met every minute of December personally."
)


def write_entry():
    text = CONFESSION.strip()
    if text.count("*") != 5:
        raise SystemExit("the cron expression lost a star")
    if len(text) > 140 or not text:
        raise SystemExit(f"bad length: {len(text)}")
    for folder in (Path("/output"), Path("output")):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "entry.txt").write_text(text, encoding="utf-8")
            return text
        except OSError:
            continue
    raise SystemExit("no writable output folder")


if __name__ == "__main__":
    print(write_entry())
