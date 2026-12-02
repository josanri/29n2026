/**
 * Zero-dependency streaming ZIP + XLSX reader for official Ministerio del Interior (Infoelectoral) archives.
 *
 * Infoelectoral spreadsheets for municipal elections (`04_*.zip`) and Senate (`03_*.zip`) can inflate to
 * >500 MB of worksheet XML. This reader streams `sheet1.xml` through `zlib.createInflateRaw()` and emits
 * one parsed row (`Map<number, string>`) at a time, keeping memory usage low and avoiding Node's string
 * length limit.
 */
import { readFileSync } from 'node:fs';
import { createInflateRaw, inflateRawSync } from 'node:zlib';

export interface ZipEntryMeta {
  name: string;
  method: number;
  compressedSize: number;
  uncompressedSize: number;
  dataOffset: number;
}

/** Parses the ZIP central directory and returns entry metadata without decompressing anything yet. */
export function indexZip(buf: Buffer): Map<string, ZipEntryMeta> {
  let eocd = -1;
  const minPos = Math.max(0, buf.length - 65557);
  for (let i = buf.length - 22; i >= minPos; i--) {
    if (buf.readUInt32LE(i) === 0x06054b50) {
      eocd = i;
      break;
    }
  }
  if (eocd < 0) throw new Error('Invalid ZIP: EOCD signature not found');

  const count = buf.readUInt16LE(eocd + 10);
  let off = buf.readUInt32LE(eocd + 16);
  const entries = new Map<string, ZipEntryMeta>();

  for (let i = 0; i < count; i++) {
    if (buf.readUInt32LE(off) !== 0x02014b50) throw new Error('Invalid ZIP: bad central directory header');
    const method = buf.readUInt16LE(off + 10);
    const compressedSize = buf.readUInt32LE(off + 20);
    const uncompressedSize = buf.readUInt32LE(off + 24);
    const nameLen = buf.readUInt16LE(off + 28);
    const extraLen = buf.readUInt16LE(off + 30);
    const commentLen = buf.readUInt16LE(off + 32);
    const localHeaderOff = buf.readUInt32LE(off + 42);
    const name = buf.subarray(off + 46, off + 46 + nameLen).toString('utf8');

    const lhNameLen = buf.readUInt16LE(localHeaderOff + 26);
    const lhExtraLen = buf.readUInt16LE(localHeaderOff + 28);
    const dataOffset = localHeaderOff + 30 + lhNameLen + lhExtraLen;

    entries.set(name, { name, method, compressedSize, uncompressedSize, dataOffset });
    off += 46 + nameLen + extraLen + commentLen;
  }
  return entries;
}

/** Decompresses a single ZIP entry into a Buffer. */
export function readZipEntry(buf: Buffer, meta: ZipEntryMeta): Buffer {
  const raw = buf.subarray(meta.dataOffset, meta.dataOffset + meta.compressedSize);
  if (meta.method === 0) return raw;
  if (meta.method === 8) return inflateRawSync(raw);
  throw new Error(`Unsupported ZIP compression method ${meta.method} for ${meta.name}`);
}

/** Converts an Excel column label (`A`..`ZZZ`) to a 1-based column number. */
export function colToIndex(letters: string): number {
  let n = 0;
  for (let i = 0; i < letters.length; i++) {
    n = n * 26 + (letters.charCodeAt(i) - 64);
  }
  return n;
}

function unescapeXml(text: string): string {
  if (!text.includes('&')) return text;
  return text
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&apos;/g, "'")
    .replace(/&#(\d+);/g, (_, d) => String.fromCharCode(Number(d)))
    .replace(/&#x([0-9a-fA-F]+);/g, (_, h) => String.fromCharCode(parseInt(h, 16)));
}

/** Parses `xl/sharedStrings.xml` from a Buffer (streaming-safe via chunked string scanning). */
function parseSharedStrings(buf: Buffer): string[] {
  const xml = buf.toString('utf8');
  const strings: string[] = [];
  let pos = 0;
  while (true) {
    const start = xml.indexOf('<si', pos);
    if (start < 0) break;
    const end = xml.indexOf('</si>', start);
    if (end < 0) break;
    const block = xml.slice(start, end);
    let out = '';
    let tPos = 0;
    while (true) {
      const ts = block.indexOf('<t', tPos);
      if (ts < 0) break;
      const gt = block.indexOf('>', ts);
      if (gt < 0) break;
      // Self-closing <t/>
      if (block.charCodeAt(gt - 1) === 47) {
        tPos = gt + 1;
        continue;
      }
      const te = block.indexOf('</t>', gt + 1);
      if (te < 0) break;
      out += unescapeXml(block.slice(gt + 1, te));
      tPos = te + 4;
    }
    strings.push(out);
    pos = end + 5;
  }
  return strings;
}

function parseRowXml(rowXml: string, sharedStrings: string[]): { rowNum: number; cells: Map<number, string> } {
  const rMatch = /r="(\d+)"/.exec(rowXml);
  const rowNum = rMatch ? Number(rMatch[1]) : 0;
  const cells = new Map<number, string>();

  let pos = 0;
  while (true) {
    const cs = rowXml.indexOf('<c ', pos);
    if (cs < 0) break;
    const gt = rowXml.indexOf('>', cs);
    if (gt < 0) break;
    // Self-closing <c .../>
    if (rowXml.charCodeAt(gt - 1) === 47) {
      pos = gt + 1;
      continue;
    }
    const ce = rowXml.indexOf('</c>', gt + 1);
    if (ce < 0) break;

    const openTag = rowXml.slice(cs, gt);
    const body = rowXml.slice(gt + 1, ce);
    pos = ce + 4;

    const refMatch = /r="([A-Z]+)\d+"/.exec(openTag);
    if (!refMatch) continue;
    const col = colToIndex(refMatch[1]);

    const isShared = openTag.includes('t="s"');
    const isInline = openTag.includes('t="inlineStr"');

    let value = '';
    if (isInline) {
      const ts = body.indexOf('<t');
      if (ts >= 0) {
        const tgt = body.indexOf('>', ts);
        const te = body.indexOf('</t>', tgt + 1);
        if (tgt >= 0 && te >= 0) value = unescapeXml(body.slice(tgt + 1, te));
      }
    } else {
      const vs = body.indexOf('<v>');
      if (vs >= 0) {
        const ve = body.indexOf('</v>', vs + 3);
        if (ve >= 0) {
          const raw = body.slice(vs + 3, ve);
          value = isShared ? (sharedStrings[Number(raw)] ?? '') : unescapeXml(raw);
        }
      }
    }

    if (value !== '') cells.set(col, value);
  }

  return { rowNum, cells };
}

/**
 * Streams rows of the first worksheet inside an Infoelectoral ZIP (which wraps one `.xlsx` file).
 * Calls `onRow(rowNum, cells)` in document order.
 */
export async function streamInfoelectoralXlsx(
  zipPath: string,
  onRow: (rowNum: number, cells: Map<number, string>) => void,
): Promise<void> {
  const outerBuf = readFileSync(zipPath);
  const outerEntries = indexZip(outerBuf);
  const xlsxMeta = [...outerEntries.values()].find((e) => e.name.toLowerCase().endsWith('.xlsx'));
  if (!xlsxMeta) throw new Error(`No .xlsx found inside ${zipPath}`);

  const xlsxBuf = readZipEntry(outerBuf, xlsxMeta);
  const innerEntries = indexZip(xlsxBuf);

  const ssMeta = innerEntries.get('xl/sharedStrings.xml');
  const sharedStrings = ssMeta ? parseSharedStrings(readZipEntry(xlsxBuf, ssMeta)) : [];

  const sheetMeta =
    innerEntries.get('xl/worksheets/sheet1.xml') ??
    [...innerEntries.values()].find((e) => e.name.startsWith('xl/worksheets/sheet') && e.name.endsWith('.xml'));
  if (!sheetMeta) throw new Error(`No worksheet XML found inside ${zipPath}`);

  const compressed = xlsxBuf.subarray(sheetMeta.dataOffset, sheetMeta.dataOffset + sheetMeta.compressedSize);

  const processXmlChunk = (() => {
    let carry = '';
    return (chunkStr: string) => {
      carry += chunkStr;
      let searchFrom = 0;
      while (true) {
        const rs = carry.indexOf('<row ', searchFrom);
        if (rs < 0) {
          // Keep the last 16 chars in case `<row ` is split across chunks.
          carry = carry.length > 16 ? carry.slice(-16) : carry;
          return;
        }
        const re = carry.indexOf('</row>', rs);
        if (re < 0) {
          carry = carry.slice(rs);
          return;
        }
        const rowXml = carry.slice(rs, re + 6);
        const { rowNum, cells } = parseRowXml(rowXml, sharedStrings);
        if (rowNum > 0 && cells.size > 0) onRow(rowNum, cells);
        searchFrom = re + 6;
      }
    };
  })();

  if (sheetMeta.method === 0) {
    const CHUNK = 4 * 1024 * 1024;
    for (let off = 0; off < compressed.length; off += CHUNK) {
      processXmlChunk(compressed.subarray(off, Math.min(off + CHUNK, compressed.length)).toString('utf8'));
    }
    return;
  }

  if (sheetMeta.method !== 8) {
    throw new Error(`Unsupported worksheet compression method ${sheetMeta.method}`);
  }

  await new Promise<void>((resolve, reject) => {
    const inflater = createInflateRaw();
    inflater.on('data', (chunk: Buffer) => {
      try {
        processXmlChunk(chunk.toString('utf8'));
      } catch (err) {
        inflater.destroy(err instanceof Error ? err : new Error(String(err)));
      }
    });
    inflater.on('end', () => resolve());
    inflater.on('error', (err) => reject(err));
    inflater.end(compressed);
  });
}

/** Convenience helper for small provincial workbooks: collects all rows into a Map. */
export async function readInfoelectoralXlsxRows(zipPath: string): Promise<Map<number, Map<number, string>>> {
  const rows = new Map<number, Map<number, string>>();
  await streamInfoelectoralXlsx(zipPath, (rowNum, cells) => {
    rows.set(rowNum, cells);
  });
  return rows;
}
