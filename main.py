"""Writes the judged Node dedupe program to /output/entry.txt.

The same program ships beside this file as main.mjs; the gate
reads entry.txt (1 to 1000 characters) and the judge compares
the Node programs.
"""

from pathlib import Path

PROGRAM = """// Fast CSV dedupe: one read, one Set pass, one write.
import { readdirSync, readFileSync, writeFileSync, mkdirSync } from "node:fs";

const name = readdirSync("/input").find((f) => f.endsWith(".in"));
const text = readFileSync(`/input/${name}`, "utf8");
mkdirSync("/output", { recursive: true });
const outPath = `/output/${name.slice(0, -3)}.out`;

if (text === "") {
  writeFileSync(outPath, "");
} else {
  const lines = text.split("\\n");
  if (lines[lines.length - 1] === "") lines.pop(); // trailing empty line
  const seen = new Set();
  const kept = [lines[0]]; // header, once, unchanged
  for (let i = 1; i < lines.length; i++) {
    const row = lines[i];
    const before = seen.size;
    seen.add(row); // one hash lookup per row
    if (seen.size !== before) kept.push(row); // first occurrence only
  }
  writeFileSync(outPath, kept.join("\\n") + "\\n");
}
"""


def main():
    assert 1 <= len(PROGRAM) <= 1000, len(PROGRAM)
    assert PROGRAM.endswith("\n") and "new Set()" in PROGRAM
    for folder in (Path("/output"), Path("output")):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "entry.txt").write_text(PROGRAM, encoding="utf-8")
            print(f"wrote {folder}/entry.txt {len(PROGRAM)} chars")
            return
        except OSError:
            continue
    raise SystemExit("no writable output folder")


if __name__ == "__main__":
    main()
