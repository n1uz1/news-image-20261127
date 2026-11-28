// The World — Friday 27 November 2026 (news-image-20261127 entry).
//
// The entry image is entry.png beside this file: a 1024x1024 newspaper-front-page
// poster drawn with Python PIL, summing up 27 November 2026 in eight stories
// (EU summit deadlock on the Ukraine loan, the Aramco refinery attack, 155 drones
// over Ukraine, the US Air Force Cloud One breach, Thanksgiving storms cutting
// power to ~600,000, Spain's snap election and New Zealand's deadlocked parliament,
// 10 killed in Gaza strikes, and Russia's record $609bn defence budget).
//
// This program verifies the image before handing it to the judge, then copies it
// to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png outside the grader).
// The gate takes a whole PNG or JPEG of at most 1 MiB and 1024 by 1024 pixels,
// and the judge sees exactly the bytes copied.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const ENTRY_PATH = new URL('./entry.png', import.meta.url);
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const MAX_BYTES = 1024 * 1024;

// Fail loudly instead of shipping a missing or oversized image.
if (!existsSync(ENTRY_PATH)) {
  throw new Error(`entry image missing: ${ENTRY_PATH.pathname}`);
}

const sizeBytes = statSync(ENTRY_PATH).size;
if (sizeBytes > MAX_BYTES) {
  throw new Error(`entry.png is ${sizeBytes} bytes, over the 1 MiB limit`);
}

// Read the PNG IHDR chunk (bytes 16-23) to confirm 1024x1024.
const header = readFileSync(ENTRY_PATH, { start: 0, end: 24 });
const width = header.readUInt32BE(16);
const height = header.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  throw new Error(`entry.png is ${width}x${height}, expected 1024x1024`);
}

console.log(`entry.png verified: ${width}x${height}, ${sizeBytes} bytes`);
copyFileSync(ENTRY_PATH, join(OUTPUT_DIR, 'entry.png'));
console.log(`copied entry.png to ${join(OUTPUT_DIR, 'entry.png')}`);
