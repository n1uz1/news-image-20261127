// The World — Friday 27 November 2026 (news-image-20261127 entry).
//
// The entry image is entry.png beside this file: a 1024x1024 newspaper-front-page
// poster drawn with Python PIL, summing up 27 November 2026 in forty stories:
// the EU summit deadlock on the Ukraine loan, the Aramco refinery attack,
// 155 drones over Ukraine, the US Air Force Cloud One breach, Thanksgiving
// storms cutting power to about 600,000 people, Spain's snap election and
// New Zealand's deadlocked parliament, 10 killed in Gaza strikes, and
// Russia's record $609bn defence budget.
//
// This program verifies the image before handing it to the judge, then copies
// it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png outside the grader).
// The gate takes a whole PNG or JPEG of at most 1 MiB and 1024 by 1024 pixels,
// and the judge sees exactly the bytes copied.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const ENTRY_URL = new URL('./entry.png', import.meta.url);
const ENTRY_PATH = ENTRY_URL.pathname;
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const MAX_BYTES = 1024 * 1024;
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;

// Fail loudly instead of shipping a missing or oversized image.
if (!existsSync(ENTRY_URL)) {
  throw new Error(`entry image missing: ${ENTRY_PATH}`);
}

const sizeBytes = statSync(ENTRY_URL).size;
if (sizeBytes > MAX_BYTES) {
  throw new Error(`entry.png is ${sizeBytes} bytes, over the 1 MiB limit`);
}

// Read the PNG signature and IHDR chunk to confirm the dimensions.
// A PNG starts with an 8-byte signature, then a 4-byte IHDR length,
// 4-byte "IHDR" tag, and the width and height as big-endian uint32s
// at offsets 16 and 20.
const header = readFileSync(ENTRY_URL);
const pngSignature = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!header.subarray(0, 8).equals(pngSignature)) {
  throw new Error('entry.png is not a PNG file');
}
const width = header.readUInt32BE(16);
const height = header.readUInt32BE(20);
if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
  throw new Error(
    `entry.png is ${width}x${height}, expected ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`,
  );
}

console.log(`entry.png verified: ${width}x${height}, ${sizeBytes} bytes`);
const destination = join(OUTPUT_DIR, 'entry.png');
copyFileSync(ENTRY_URL, destination);
console.log(`copied entry.png to ${destination}`);
