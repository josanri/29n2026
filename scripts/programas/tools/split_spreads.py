"""Split a PDF of scanned spreads (two printed pages side by side) into one page per printed page.

Each page of the PDF is one scan. A scan wider than it is high is a spread: the script cuts it at the middle
of the widest strip without ink near its centre (the gutter). A half without ink (the inside of a cover) is
left out. A page with colour (a cover) is stored as a JPEG. A page of black text is stored in black and
white with CCITT Group 4 compression, at the resolution of the scan, after the paper is made white. The page
size comes from the resolution of the scan, so the printed size is kept.

The script also writes each page at full resolution in grey (`pNN.png`), for the OCR of Windows
(`scripts/ocr_pages.ps1`): the boxes of the OCR are then in pixels of the scan at `--dpi`, as
`scripts/ocr_text_layer.py --conservar` expects.

Usage (from the folder of the repository):
  python scripts/split_spreads.py ORIGINAL.pdf OUT.pdf PAGES_DIR [--dpi 360] [--ancho 1240] [--calidad 60] [--gris]
"""
from __future__ import annotations

# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import argparse
import io
from pathlib import Path

import fitz
from PIL import Image, ImageStat

from ocr_text_layer import add_scan, g4_data

INK = 110  # a pixel darker than this is ink


def scan(document: fitz.Document, page: fitz.Page) -> Image.Image:
    images = page.get_images(full=True)
    if len(images) != 1 or page.get_text().strip():
        raise SystemExit(f'Page {page.number + 1} is not one scan without text')
    pixmap = fitz.Pixmap(document, images[0][0])
    if pixmap.alpha or pixmap.n > 3:
        pixmap = fitz.Pixmap(fitz.csRGB, pixmap)
    mode = 'RGB' if pixmap.n == 3 else 'L'
    return Image.frombytes(mode, (pixmap.width, pixmap.height), pixmap.samples)


def ink_columns(grey: Image.Image) -> list[int]:
    """The number of ink pixels in each column (of the central band of rows, without the edges of the scan)."""
    width, height = grey.size
    band = grey.crop((0, height // 10, width, height - height // 10))
    mask = band.point(lambda v: 255 if v < INK else 0)
    # BOX resize averages each column: a value above 0 means at least 0.2 % of ink pixels (one speck is not ink).
    return list(mask.resize((width, 1), Image.Resampling.BOX).getdata())


def gutter(grey: Image.Image) -> int:
    """The x of the middle of the widest strip without ink in the central 30 % of the spread."""
    columns = ink_columns(grey)
    width = len(columns)
    start, stop = int(width * 0.35), int(width * 0.65)
    best, best_length, run_start = width // 2, 0, None
    for x in range(start, stop + 1):
        blank = x < stop and columns[x] == 0
        if blank and run_start is None:
            run_start = x
        elif not blank and run_start is not None:
            if x - run_start > best_length:
                best, best_length = (run_start + x) // 2, x - run_start
            run_start = None
    return best


def has_ink(grey: Image.Image) -> bool:
    """False for a blank half: less than 0.05 % of ink pixels away from the edges of the scan."""
    width, height = grey.size
    inner = grey.crop((width // 10, height // 10, width - width // 10, height - height // 10))
    histogram = inner.histogram()
    return sum(histogram[:INK]) / (inner.width * inner.height) > 0.0005


def is_colour(image: Image.Image) -> bool:
    if image.mode != 'RGB':
        return False
    saturation = image.convert('HSV').split()[1]
    return ImageStat.Stat(saturation).mean[0] > 40


def clean(grey: Image.Image) -> Image.Image:
    """Makes the paper white and keeps the ink: the levels go from the ink to the paper (the median of the page,
    which is mostly paper, less a margin). The JPEG of a page without the grain of the paper is much smaller."""
    histogram = grey.histogram()
    total, count, median = sum(histogram), 0, 255
    for level, number in enumerate(histogram):
        count += number
        if count >= total / 2:
            median = level
            break
    white = max(median - 25, 128)
    black = 40
    return grey.point(lambda v: 0 if v <= black else 255 if v >= white else round((v - black) * 255 / (white - black)))


def jpeg(image: Image.Image, width: int, quality: int) -> bytes:
    if image.width > width:
        image = image.resize((width, round(image.height * width / image.width)), Image.Resampling.LANCZOS)
    buffer = io.BytesIO()
    image.save(buffer, format='JPEG', quality=quality, optimize=True, progressive=True)
    return buffer.getvalue()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('original', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('pages', type=Path, help='folder for the full-resolution pages (pNN.png) for the OCR')
    parser.add_argument('--dpi', type=float, default=360, help='resolution of the scans')
    parser.add_argument('--ancho', type=int, default=1240, help='maximum width in pixels of a colour page')
    parser.add_argument('--calidad', type=int, default=60, help='JPEG quality of a colour page')
    parser.add_argument('--gris', action='store_true',
                        help='store a page of black text as a grey JPEG, not in black and white (a scan of low '
                             'resolution, or with the shadow of the gutter, loses letters in black and white)')
    args = parser.parse_args()

    source = fitz.open(args.original)
    args.pages.mkdir(parents=True, exist_ok=True)
    out = fitz.open()
    for page in source:
        image = scan(source, page)
        grey = image.convert('L')
        if image.width > image.height:
            x = gutter(grey)
            halves = [image.crop((0, 0, x, image.height)), image.crop((x, 0, image.width, image.height))]
        else:
            halves = [image]
        for half in halves:
            half_grey = half.convert('L')
            if not has_ink(half_grey):
                print(f'scan {page.number + 1}: a blank half left out')
                continue
            colour = is_colour(half)
            number = len(out) + 1
            half_grey.save(args.pages / f'p{number:02d}.png')
            new = out.new_page(width=half.width * 72 / args.dpi, height=half.height * 72 / args.dpi)
            if colour:
                data = jpeg(half, args.ancho, args.calidad)
                new.insert_image(new.rect, stream=data)
            elif args.gris:
                data = jpeg(clean(half_grey), args.ancho, args.calidad)
                new.insert_image(new.rect, stream=data)
            else:
                data, width, height = g4_data(clean(half_grey), 128)
                add_scan(out, new, data, width, height)
            print(f'p{number}: scan {page.number + 1}, {half.width}x{half.height}, {"colour" if colour else "grey" if args.gris else "black and white"}, {len(data) // 1024} KB')
    out.save(args.out, garbage=4, deflate=True)
    print(f'{args.out}: {len(out)} pages, {args.out.stat().st_size / 1024:.0f} KB ({args.original.stat().st_size / 1024:.0f} KB before)')


if __name__ == '__main__':
    main()
