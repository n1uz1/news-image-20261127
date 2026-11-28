const { mkdirSync, readFileSync, statSync, writeFileSync } = require("node:fs");
const { createHash } = require("node:crypto");
const { join, resolve } = require("node:path");
const { crc32, inflateSync } = require("node:zlib");

const LIMIT = 1024 * 1024;
const SIGNATURE = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
const CHANNELS = new Map([[0, 1], [2, 3], [3, 1], [4, 2], [6, 4]]);
const DEPTHS = new Map([
  [0, [1, 2, 4, 8, 16]], [2, [8, 16]], [3, [1, 2, 4, 8]],
  [4, [8, 16]], [6, [8, 16]],
]);
const ADAM7 = [
  [0, 0, 8, 8], [4, 0, 8, 8], [0, 4, 4, 8], [2, 0, 4, 4],
  [0, 2, 2, 4], [1, 0, 2, 2], [0, 1, 1, 2],
];

function verifyPng(bytes) {
  if (bytes.length > LIMIT) throw new Error("entry.png exceeds 1 MiB");
  if (!bytes.subarray(0, 8).equals(SIGNATURE)) {
    throw new Error("entry.png has an invalid PNG signature");
  }

  let offset = 8;
  let header;
  let palette = false;
  let afterData = false;
  let ended = false;
  const data = [];
  while (offset + 12 <= bytes.length) {
    const length = bytes.readUInt32BE(offset);
    const end = offset + 12 + length;
    if (end > bytes.length) throw new Error("entry.png contains a truncated PNG chunk");

    const type = bytes.toString("latin1", offset + 4, offset + 8);
    if (!/^[A-Za-z]{2}[A-Z][A-Za-z]$/.test(type)) {
      throw new Error("entry.png contains an invalid PNG chunk type");
    }
    if (crc32(bytes.subarray(offset + 4, end - 4)) !== bytes.readUInt32BE(end - 4)) {
      throw new Error(`entry.png has an invalid ${type} checksum`);
    }

    const chunk = bytes.subarray(offset + 8, end - 4);
    if (!header && type !== "IHDR") throw new Error("PNG must begin with IHDR");
    if (data.length && type !== "IDAT") afterData = true;
    switch (type) {
      case "IHDR": {
        if (header || length !== 13) throw new Error("Invalid PNG image header");
        const width = chunk.readUInt32BE(0);
        const height = chunk.readUInt32BE(4);
        if (width !== 1024 || height !== 1024) {
          throw new Error(`entry.png must be 1024 × 1024, got ${width} × ${height}`);
        }
        const [depth, color, compression, filter, interlace] = chunk.subarray(8);
        if (!DEPTHS.get(color)?.includes(depth) || compression || filter || interlace > 1) {
          throw new Error("Invalid PNG image encoding");
        }
        header = { width, height, depth, color, interlace };
        break;
      }
      case "PLTE":
        if (palette || afterData || !length || length % 3 || length > 768 ||
            header.color === 0 || header.color === 4 ||
            (header.color === 3 && length / 3 > 2 ** header.depth)) {
          throw new Error("Invalid PNG palette");
        }
        palette = true;
        break;
      case "IDAT":
        if (afterData || (header.color === 3 && !palette)) {
          throw new Error("Invalid PNG image data order");
        }
        data.push(chunk);
        break;
      case "IEND":
        if (length || end !== bytes.length) throw new Error("Invalid PNG end marker");
        ended = true;
        break;
      default:
        if (/^[A-Z]/.test(type)) throw new Error(`Unsupported critical PNG chunk ${type}`);
    }
    offset = end;
  }
  if (!ended || !data.length) throw new Error("entry.png is missing PNG image data or IEND");

  const passes = header.interlace ? ADAM7 : [[0, 0, 1, 1]];
  const scanlines = passes.map(([x, y, dx, dy]) => {
    const columns = Math.ceil((header.width - x) / dx);
    const rows = Math.ceil((header.height - y) / dy);
    const rowBytes = Math.ceil(columns * CHANNELS.get(header.color) * header.depth / 8) + 1;
    return { rows, rowBytes };
  });
  const expected = scanlines.reduce((total, { rows, rowBytes }) => total + rows * rowBytes, 0);
  const compressed = Buffer.concat(data);
  const { buffer: pixels, engine } = inflateSync(compressed, {
    maxOutputLength: expected,
    info: true,
  });
  if (pixels.length !== expected || engine.bytesWritten !== compressed.length) {
    throw new Error("PNG image data length does not match its header");
  }
  let rowStart = 0;
  for (const { rows, rowBytes } of scanlines) {
    for (let row = 0; row < rows; row++, rowStart += rowBytes) {
      if (pixels[rowStart] > 4) throw new Error("Invalid PNG scanline filter");
    }
  }
}

try {
  const source = join(__dirname, "entry.png");
  const outputDir = resolve(process.env.MAKEFUN_OUTPUT_DIR || "out");
  const output = join(outputDir, "entry.png");
  if (statSync(source).size > LIMIT) throw new Error("entry.png exceeds 1 MiB");
  const bytes = readFileSync(source);
  verifyPng(bytes);
  mkdirSync(outputDir, { recursive: true });
  if (output !== source) writeFileSync(output, bytes);
  if (!readFileSync(output).equals(bytes)) throw new Error("Output differs from source entry.png");
  console.log(`Verified ${output} (${bytes.length} bytes, SHA-256 ${createHash("sha256").update(bytes).digest("hex")})`);
} catch (error) {
  console.error(`Could not export entry.png: ${error.message}`);
  process.exitCode = 1;
}
