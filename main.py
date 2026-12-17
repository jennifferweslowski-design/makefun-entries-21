"""One-line excuse for the last Christmas cookie."""

from pathlib import Path

EXCUSE = (
    "Santa left a note saying 'no more cookies,' so I ate the last "
    "one out of respect for his doctor's orders."
)
LIMIT = 120


def main() -> None:
    assert 1 <= len(EXCUSE) <= LIMIT, len(EXCUSE)
    assert "\n" not in EXCUSE
    out_dir = Path("/output")
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        target = out_dir / "entry.txt"
        target.write_text(EXCUSE, encoding="utf-8")
    except OSError:
        local = Path("output")
        local.mkdir(exist_ok=True)
        (local / "entry.txt").write_text(EXCUSE, encoding="utf-8")
    print(EXCUSE)


if __name__ == "__main__":
    main()
