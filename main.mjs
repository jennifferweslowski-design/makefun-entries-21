// Fast CSV dedupe: one read, one Set pass, one write.
import { readdirSync, readFileSync, writeFileSync, mkdirSync } from "node:fs";

const name = readdirSync("/input").find((f) => f.endsWith(".in"));
const text = readFileSync(`/input/${name}`, "utf8");
mkdirSync("/output", { recursive: true });
const outPath = `/output/${name.slice(0, -3)}.out`;

if (text === "") {
  writeFileSync(outPath, "");
} else {
  const lines = text.split("\n");
  if (lines[lines.length - 1] === "") lines.pop(); // trailing empty line
  const seen = new Set();
  const kept = [lines[0]]; // header, once, unchanged
  for (let i = 1; i < lines.length; i++) {
    const row = lines[i];
    const before = seen.size;
    seen.add(row); // one hash lookup per row
    if (seen.size !== before) kept.push(row); // first occurrence only
  }
  writeFileSync(outPath, kept.join("\n") + "\n");
}
