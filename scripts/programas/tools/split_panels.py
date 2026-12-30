"""Cut each sheet of a scanned folded leaflet (a triptych) into its panels: one page of the output for each panel.

The pages show the scan of the original without any change (the same image, in colour, with a clip), so the file
weighs almost the same as the original. Each page has one column of text, which makes the OCR and the selection of
text easier. The panels have equal width.

Usage:
  python scripts/programas/split_panels.py ORIGINAL.pdf OUT.pdf --paneles 3 --orden 1.3,2.1,2.2,2.3,1.1,1.2 [--titulo TEXT]

--orden gives the output pages as «sheet.panel» (from 1, panels from left to right).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import fitz


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('original', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--paneles', type=int, default=3)
    parser.add_argument('--orden', required=True, help='output pages as sheet.panel, separated by commas')
    parser.add_argument('--titulo', default='')
    args = parser.parse_args()

    source = fitz.open(args.original)
    out = fitz.open()
    for item in args.orden.split(','):
        sheet, panel = (int(x) for x in item.split('.'))
        page = source[sheet - 1]
        if page.get_text().strip():
            raise SystemExit(f'Sheet {sheet} already has text')
        width = page.rect.width / args.paneles
        clip = fitz.Rect(width * (panel - 1), 0, width * panel, page.rect.height)
        new = out.new_page(width=clip.width, height=clip.height)
        new.show_pdf_page(new.rect, source, sheet - 1, clip=clip)
    out.set_metadata({'title': args.titulo or source.metadata.get('title', '').strip(),
                      'producer': 'PyMuPDF (scripts/programas/split_panels.py)'})
    out.save(args.out, garbage=4, deflate=True)
    print(f'{args.out}: {len(out)} pages, {args.out.stat().st_size / 1024:.0f} KB '
          f'({args.original.stat().st_size / 1024:.0f} KB before)')


if __name__ == '__main__':
    main()
