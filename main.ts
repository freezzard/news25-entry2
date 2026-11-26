// news-image-20261125 entry 2 (Node 22, standard library only).
//
// The entry image sits beside this file as entry.png: a 1024x1024 digest of
// Wednesday 25 November 2026, painted at build time by build_paint.py. This
// program copies it to /output/entry.png after proving, byte by byte, that
// it is a whole, well-formed PNG inside the competition limits. It touches
// no network, writes nothing but the one output file, and produces the same
// bytes on every run.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

type PngSlice = {
  kind: string;
  offset: number;
  dataStart: number;
  dataLength: number;
  storedCrc: number;
  computedCrc: number;
};

type PngReport = {
  valid: boolean;
  reason: string;
  width: number;
  height: number;
  sliceCount: number;
  sliceKinds: string;
  byteCount: number;
  sha256: string;
};

type FetchResult = {
  bytes: Buffer | undefined;
  fetchError: string;
};

type CopyResult = {
  copied: boolean;
  destination: string;
  report: PngReport;
};

const WANT_WIDTH = 1024;
const WANT_HEIGHT = 1024;
const BYTE_LIMIT = 1048576;
const MAGIC: ReadonlyArray<number> = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const HEAD_LEN = 8;
const CRC_LEN = 4;
const LEN_LEN = 4;
const IHDR_LEN = 13;
const DEPTH_AT = 8;
const TYPE_AT = 9;
const DEPTH_WANT = 8;
const TYPE_RGB = 2;
const TYPE_RGBA = 6;

const CRC_LOOKUP: ReadonlyArray<number> = makeCrcLookup();

function makeCrcLookup(): Array<number> {
  const lookup: Array<number> = [];
  for (let slot = 0; slot < 256; slot += 1) {
    let value = slot;
    for (let bit = 0; bit < 8; bit += 1) {
      const lowSet = (value & 1) !== 0;
      value = lowSet ? (value >>> 1) ^ 0xedb88320 : value >>> 1;
    }
    lookup.push(value >>> 0);
  }
  return lookup;
}

function crcOf(bytes: Buffer, from: number, to: number): number {
  let running = 0xffffffff;
  for (let pos = from; pos < to; pos += 1) {
    const slot = (running ^ bytes[pos]) & 0xff;
    running = (running >>> 8) ^ CRC_LOOKUP[slot];
  }
  return (running ^ 0xffffffff) >>> 0;
}

function hashOf(bytes: Buffer): string {
  return createHash("sha256").update(bytes).digest("hex");
}

function readU32(bytes: Buffer, at: number): number {
  const b0 = bytes[at] << 24;
  const b1 = bytes[at + 1] << 16;
  const b2 = bytes[at + 2] << 8;
  const b3 = bytes[at + 3];
  return (b0 | b1 | b2 | b3) >>> 0;
}

function magicOk(bytes: Buffer): boolean {
  if (bytes.length < MAGIC.length) {
    return false;
  }
  let hits = 0;
  for (let pos = 0; pos < MAGIC.length; pos += 1) {
    if (bytes[pos] === MAGIC[pos]) {
      hits += 1;
    }
  }
  return hits === MAGIC.length;
}

function badReport(reason: string, bytes: Buffer): PngReport {
  return {
    valid: false,
    reason: reason,
    width: 0,
    height: 0,
    sliceCount: 0,
    sliceKinds: "",
    byteCount: bytes.length,
    sha256: hashOf(bytes),
  };
}

function kindList(slices: Array<PngSlice>): string {
  const kinds: Array<string> = [];
  for (const slice of slices) {
    kinds.push(slice.kind);
  }
  return kinds.join(",");
}

function walkSlices(bytes: Buffer): { slices: Array<PngSlice>; flaw: string } {
  const found: Array<PngSlice> = [];
  let flaw = "";
  let pos = MAGIC.length;
  let sawEnd = false;
  while (pos + HEAD_LEN <= bytes.length) {
    const dataLength = readU32(bytes, pos);
    const kindText = bytes.subarray(pos + LEN_LEN, pos + HEAD_LEN).toString("latin1");
    const dataStart = pos + HEAD_LEN;
    const dataEnd = dataStart + dataLength;
    const crcStart = dataEnd;
    const crcEnd = crcStart + CRC_LEN;
    if (crcEnd > bytes.length) {
      flaw = "truncated chunk " + kindText;
      break;
    }
    const stored = readU32(bytes, crcStart);
    const computed = crcOf(bytes, pos + LEN_LEN, dataEnd);
    const slice: PngSlice = {
      kind: kindText,
      offset: pos,
      dataStart: dataStart,
      dataLength: dataLength,
      storedCrc: stored,
      computedCrc: computed,
    };
    found.push(slice);
    if (kindText === "IEND") {
      sawEnd = true;
      pos = crcEnd;
      break;
    }
    pos = crcEnd;
  }
  if (flaw === "" && sawEnd === false) {
    flaw = "missing IEND chunk";
  }
  if (flaw === "" && pos !== bytes.length) {
    flaw = "trailing bytes after IEND";
  }
  return { slices: found, flaw: flaw };
}

function verifyPng(bytes: Buffer): PngReport {
  const digest = hashOf(bytes);
  if (bytes.length === 0) {
    return {
      valid: false,
      reason: "empty file",
      width: 0,
      height: 0,
      sliceCount: 0,
      sliceKinds: "",
      byteCount: 0,
      sha256: digest,
    };
  }
  if (bytes.length > BYTE_LIMIT) {
    return badReport("file over 1 MiB", bytes);
  }
  if (magicOk(bytes) === false) {
    return badReport("bad PNG signature", bytes);
  }
  const walked = walkSlices(bytes);
  if (walked.flaw !== "") {
    return badReport(walked.flaw, bytes);
  }
  const head = walked.slices[0];
  if (head === undefined || head.kind !== "IHDR" || head.dataLength !== IHDR_LEN) {
    return badReport("first chunk is not a 13-byte IHDR", bytes);
  }
  const picWidth = readU32(bytes, head.dataStart);
  const picHeight = readU32(bytes, head.dataStart + 4);
  if (picWidth !== WANT_WIDTH || picHeight !== WANT_HEIGHT) {
    return badReport("image is not 1024x1024", bytes);
  }
  const depth = bytes[head.dataStart + DEPTH_AT];
  const colorType = bytes[head.dataStart + TYPE_AT];
  const typeOk = colorType === TYPE_RGB || colorType === TYPE_RGBA;
  if (depth !== DEPTH_WANT || typeOk === false) {
    return badReport("unsupported PNG pixel format", bytes);
  }
  let dataSlices = 0;
  let crcFlaw = "";
  for (const slice of walked.slices) {
    if (slice.kind === "IDAT") {
      dataSlices += 1;
    }
    if (slice.storedCrc !== slice.computedCrc) {
      crcFlaw = "CRC mismatch in chunk " + slice.kind;
    }
  }
  if (dataSlices === 0) {
    return badReport("no IDAT chunk", bytes);
  }
  if (crcFlaw !== "") {
    return badReport(crcFlaw, bytes);
  }
  return {
    valid: true,
    reason: "ok",
    width: picWidth,
    height: picHeight,
    sliceCount: walked.slices.length,
    sliceKinds: kindList(walked.slices),
    byteCount: bytes.length,
    sha256: digest,
  };
}

function envOutDir(): string {
  const envDir = process.env.MAKEFUN_OUTPUT_DIR;
  const picked = envDir !== undefined && envDir !== "" ? envDir : "/output";
  return picked;
}

function fetchEntry(sourcePath: string): FetchResult {
  let loadedBytes: Buffer | undefined = undefined;
  let fetchError = "";
  try { loadedBytes = readFileSync(sourcePath); } catch (caughtErr) {
    fetchError = caughtErr instanceof Error ? caughtErr.message : String(caughtErr);
  }
  return { bytes: loadedBytes, fetchError: fetchError };
}

function storeCopy(sourceBytes: Buffer, targetPath: string, outDir: string): PngReport {
  mkdirSync(outDir, { recursive: true });
  writeFileSync(targetPath, sourceBytes);
  const recheck = verifyPng(readFileSync(targetPath));
  return recheck;
}

function runCopy(): CopyResult {
  const scriptDir = dirname(fileURLToPath(import.meta.url));
  const sourcePath = join(scriptDir, "entry.png");
  const outDir = envOutDir();
  const targetPath = join(outDir, "entry.png");
  const fetched = fetchEntry(sourcePath);
  if (fetched.bytes === undefined) {
    const loadReport: PngReport = {
      valid: false,
      reason: "cannot read entry.png: " + fetched.fetchError,
      width: 0,
      height: 0,
      sliceCount: 0,
      sliceKinds: "",
      byteCount: 0,
      sha256: "",
    };
    return { copied: false, destination: targetPath, report: loadReport };
  }
  const entryReport = verifyPng(fetched.bytes);
  if (entryReport.valid === false) {
    return { copied: false, destination: targetPath, report: entryReport };
  }
  const storedReport = storeCopy(fetched.bytes, targetPath, outDir);
  const sameBytes = storedReport.sha256 === entryReport.sha256;
  if (sameBytes === false) {
    storedReport.valid = false;
    storedReport.reason = "written copy differs from source";
    return { copied: false, destination: targetPath, report: storedReport };
  }
  return { copied: true, destination: targetPath, report: entryReport };
}

function reportLines(report: PngReport): Array<string> {
  const lines: Array<string> = [];
  lines.push("entry.png bytes: " + report.byteCount);
  lines.push("entry.png sha256: " + report.sha256);
  lines.push("entry.png size: " + report.width + "x" + report.height);
  lines.push("entry.png chunks: " + report.sliceCount + " (" + report.sliceKinds + ")");
  lines.push("entry.png check: " + report.reason);
  return lines;
}

function main(): void {
  const outcome = runCopy();
  const lines = reportLines(outcome.report);
  for (const line of lines) {
    console.log(line);
  }
  if (outcome.copied) {
    console.log("copied to " + outcome.destination);
    return;
  }
  console.error("entry copy refused: " + outcome.report.reason);
  process.exitCode = 1;
}

main();
