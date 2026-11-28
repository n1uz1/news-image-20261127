import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

// Entry point for the news-image entry: verifies the generated front page
// and copies it to the output directory the grader reads from.
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1024 * 1024; // the bounty caps the image at 1 MiB
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;

function fail(message: string): never {
  console.error("main.ts:", message);
  process.exit(1);
}

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");

if (!existsSync(source)) {
  fail("entry.png is missing next to main.ts — run gen_news.py first");
}
const bytes = readFileSync(source);
if (!bytes.subarray(0, 8).equals(PNG_SIGNATURE)) {
  fail("entry.png is not a PNG file");
}
const size = statSync(source).size;
if (size > MAX_BYTES) {
  fail(`entry.png is ${size} bytes, over the 1 MiB limit`);
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
  fail(`entry.png is ${width}x${height}, expected 1024x1024`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR || "out";
mkdirSync(outDir, { recursive: true });
copyFileSync(source, join(outDir, "entry.png"));
console.log(`entry.png OK: ${width}x${height}, ${size} bytes`);
console.log(`copied entry.png to ${outDir}/entry.png`);
// A second check after the copy, so a truncated write is caught here too.
const copied = statSync(join(outDir, "entry.png")).size;
if (copied !== size) {
  fail(`copied entry.png is ${copied} bytes, expected ${size}`);
}
console.log("copy verified: sizes match");
