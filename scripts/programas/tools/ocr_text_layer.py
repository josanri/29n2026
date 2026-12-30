"""Make a scanned program PDF smaller and searchable: each page keeps its scan, stored as a black-and-white
image with CCITT Group 4 compression, and gets an invisible text layer from a reviewed transcription.

The positions of the text come from the OCR of Windows (`scripts/ocr_pages.ps1`, one JSON per page with the
lines and their boxes in pixels). The text comes from the transcription, which has one printed line per line
and «## <n>» before the lines of page n. Each transcription line goes to the box of the OCR line that it
matches best, in reading order. A line that the OCR did not read gets a box between its neighbours.

Usage:
  python scripts/ocr_text_layer.py ORIGINAL.pdf OCR TRANSCRIPTION.txt OUT.pdf [--umbral 128] [--titulo TEXT]
  python scripts/ocr_text_layer.py PAGES.pdf OCR TRANSCRIPTION.txt OUT.pdf --conservar --dpi 360 [--titulo TEXT]
  python scripts/ocr_text_layer.py PAGES.pdf OCR TRANSCRIPTION.txt OUT.pdf --conservar --dpi 300 --orden-ocr

With --orden-ocr the OCR lines keep their order (Tesseract, which reads each column in turn): a page in two
columns then aligns with a transcription in reading order.

With --conservar the images of the pages do not change (a PDF that `scripts/split_spreads.py` made): the
script adds only the text layer, and the boxes of the OCR are in pixels of a scan at --dpi.

OCR is a folder with `p01.json`, `p02.json`… or one JSON file `{"<page>": [lines]}` (as
`scripts/data/1994/europeas/ruiz-mateos-ocr.json`). The boxes are in pixels of the scan of each page.
Use it only for a PDF whose pages are one scan each, without text.
"""
from __future__ import annotations

import argparse
import difflib
import io
import json
import re
import unicodedata
from pathlib import Path

import fitz
from PIL import Image, TiffImagePlugin

FONT = 'helv'


def read_transcription(path: Path) -> dict[int, list[str]]:
    pages: dict[int, list[str]] = {}
    current = None
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        marker = re.fullmatch(r'## (\d+)', line)
        if marker:
            current = int(marker.group(1))
            pages[current] = []
        elif line and not line.startswith('#') and current is not None:
            pages[current].append(line)
    return pages


def read_ocr(ocr: Path, number: int) -> list[dict]:
    """The OCR lines of page `number`, from a folder of page files or from one file of all the pages."""
    if ocr.is_dir():
        page_file = ocr / f'p{number:02d}.json'
        lines = json.loads(page_file.read_text(encoding='utf-8')) if page_file.exists() else []
    else:
        lines = json.loads(ocr.read_text(encoding='utf-8')).get(str(number), [])
    return [lines] if isinstance(lines, dict) else lines


def key(text: str) -> str:
    """Letters and digits only, without accents, in lower case: the OCR changes the rest."""
    plain = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]', '', plain)


def similarity(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, key(a), key(b), autojunk=False).ratio()


def align(lines: list[str], boxes: list[dict]) -> list[dict | None]:
    """The OCR box of each transcription line, in order (Needleman-Wunsch with gaps at no cost)."""
    n, m = len(lines), len(boxes)
    score = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            s = similarity(lines[i - 1], boxes[j - 1]['t'])
            match = score[i - 1][j - 1] + (s if s >= 0.45 else -1)
            score[i][j] = max(match, score[i - 1][j], score[i][j - 1])
    result: list[dict | None] = [None] * n
    i, j = n, m
    while i and j:
        s = similarity(lines[i - 1], boxes[j - 1]['t'])
        if s >= 0.45 and score[i][j] == score[i - 1][j - 1] + s:
            result[i - 1] = boxes[j - 1]
            i, j = i - 1, j - 1
        elif score[i][j] == score[i - 1][j]:
            i -= 1
        else:
            j -= 1
    return result


def fill_gaps(found: list[dict | None], boxes: list[dict]) -> list[dict]:
    """A box for each line that the OCR did not read, between the boxes of its neighbours."""
    if not boxes:
        return []
    left = min(b['x0'] for b in boxes)
    right = max(b['x1'] for b in boxes)
    height = sorted(b['y1'] - b['y0'] for b in boxes)[len(boxes) // 2]
    tops = sorted(b['y0'] for b in boxes)
    steps = sorted(b - a for a, b in zip(tops, tops[1:]) if b - a > height * 0.8) or [height * 1.3]
    pitch = steps[len(steps) // 2]
    out: list[dict] = []
    for index, box in enumerate(found):
        if box:
            out.append(box)
            continue
        before = next(((k, b) for k, b in reversed(list(enumerate(found[:index]))) if b), None)
        after = next(((k, b) for k, b in enumerate(found) if k > index and b), None)
        if before:
            top = before[1]['y0'] + (index - before[0]) * pitch
        elif after:
            top = after[1]['y0'] - (after[0] - index) * pitch
        else:
            top = 0
        out.append({'x0': left, 'y0': int(top), 'x1': right, 'y1': int(top + height)})
    return out


def g4_image(page_pixmap: fitz.Pixmap, threshold: int) -> tuple[bytes, int, int]:
    """The raw CCITT Group 4 data of the scan, black and white."""
    mode = 'RGB' if page_pixmap.n >= 3 else 'L'
    image = Image.frombytes(mode, (page_pixmap.width, page_pixmap.height), page_pixmap.samples).convert('L')
    return g4_data(image, threshold)


def g4_data(image: Image.Image, threshold: int) -> tuple[bytes, int, int]:
    """The raw CCITT Group 4 data of a grey image, black and white at `threshold`."""
    bilevel = image.point(lambda v: 255 if v >= threshold else 0).convert('1')
    TiffImagePlugin.WRITE_LIBTIFF = True
    buffer = io.BytesIO()
    bilevel.save(buffer, format='TIFF', compression='group4', tiffinfo={278: bilevel.height})
    tiff = Image.open(io.BytesIO(buffer.getvalue()))
    offsets, counts = tiff.tag_v2[273], tiff.tag_v2[279]
    if len(offsets) != 1:
        raise SystemExit('The TIFF has more than one strip')
    data = buffer.getvalue()[offsets[0]:offsets[0] + counts[0]]
    return data, bilevel.width, bilevel.height


def add_scan(out: fitz.Document, page: fitz.Page, data: bytes, width: int, height: int) -> None:
    """Draws the Group 4 scan on the whole page, without decoding it again. Each page gets its own image object."""
    xref = out.get_new_xref()
    out.update_object(xref, '<<>>')
    out.update_stream(xref, data, compress=False)
    # update_stream writes its own /Filter: the keys of the image go after it. libtiff writes the bits with
    # 1 = white (BlackIsZero), so for the CCITT decoder of the PDF a 1 bit is black: BlackIs1 true.
    for name, value in (('Type', '/XObject'), ('Subtype', '/Image'), ('Width', str(width)), ('Height', str(height)),
                        ('ColorSpace', '/DeviceGray'), ('BitsPerComponent', '1'), ('Filter', '/CCITTFaxDecode'),
                        ('DecodeParms', f'<</K -1/Columns {width}/Rows {height}/BlackIs1 true>>')):
        out.xref_set_key(xref, name, value)
    page.insert_image(page.rect, xref=xref)


def add_text(page: fitz.Page, lines: list[str], boxes: list[dict], scale_x: float, scale_y: float) -> None:
    """Writes each line, invisible, over its box: the font size fills the height and a matrix fills the width."""
    for text, box in zip(lines, boxes):
        x0, y0 = box['x0'] * scale_x, box['y0'] * scale_y
        x1, y1 = box['x1'] * scale_x, box['y1'] * scale_y
        size = max((y1 - y0) * 0.95, 3)
        width = fitz.get_text_length(text, fontname=FONT, fontsize=size)
        if width <= 0:
            continue
        stretch = (x1 - x0) / width
        origin = fitz.Point(x0, y1 - (y1 - y0) * 0.18)
        page.insert_text(origin, text, fontname=FONT, fontsize=size, render_mode=3,
                         morph=(origin, fitz.Matrix(stretch, 1)))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('original', type=Path)
    parser.add_argument('ocr', type=Path)
    parser.add_argument('transcription', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--umbral', type=int, default=128, help='grey level that separates black from white')
    parser.add_argument('--titulo', default='', help='title for the metadata of the PDF')
    parser.add_argument('--conservar', action='store_true', help='keep the images of the pages, add only the text')
    parser.add_argument('--dpi', type=float, default=360, help='with --conservar: resolution of the OCR boxes')
    parser.add_argument('--orden-ocr', action='store_true',
                        help='keep the order of the OCR lines (Tesseract reads the columns in order); without it the '
                             'lines are sorted by rows, as the OCR of Windows needs')
    args = parser.parse_args()

    source = fitz.open(args.original)
    pages = read_transcription(args.transcription)
    out = fitz.open(args.original) if args.conservar else fitz.open()
    report = []
    for number, page in enumerate(source, start=1):
        if page.get_text().strip():
            raise SystemExit(f'Page {number} already has text')
        if args.conservar:
            new = out[number - 1]
            scale_x = scale_y = 72 / args.dpi
        else:
            images = page.get_images(full=True)
            if len(images) != 1:
                raise SystemExit(f'Page {number} is not one scan')
            pixmap = fitz.Pixmap(source, images[0][0])
            if pixmap.alpha:
                pixmap = fitz.Pixmap(pixmap, 0)
            data, width, height = g4_image(pixmap, args.umbral)
            new = out.new_page(width=page.rect.width, height=page.rect.height)
            add_scan(out, new, data, width, height)
            scale_x, scale_y = page.rect.width / width, page.rect.height / height

        boxes = list(read_ocr(args.ocr, number))
        if not args.orden_ocr:
            boxes.sort(key=lambda b: (b['y0'] // 12, b['x0']))
        lines = pages.get(number, [])
        found = align(lines, boxes)
        placed = fill_gaps(found, boxes)
        add_text(new, lines, placed, scale_x, scale_y)
        report.append((number, len(lines), sum(1 for b in found if b)))

    out.set_metadata({
        'title': args.titulo or source.metadata.get('title', '').strip(),
        'producer': 'PyMuPDF (scripts/ocr_text_layer.py)',
        'creator': source.metadata.get('creator', ''),
    })
    out.save(args.out, garbage=4, deflate=True)
    for number, total, matched in report:
        if total and matched < total:
            print(f'p{number}: {matched}/{total} lines placed on an OCR box, the rest between neighbours')
    print(f'{args.out}: {args.out.stat().st_size / 1024:.0f} KB ({args.original.stat().st_size / 1024:.0f} KB before)')


if __name__ == '__main__':
    main()
