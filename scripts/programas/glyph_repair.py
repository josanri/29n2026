"""Reads a PDF whose fonts have a wrong ToUnicode table: the glyph names of the embedded font give the real letter."""
import io

from fontTools import agl
from fontTools.ttLib import TTFont


def glyph_orders(doc, prefix):
    orders = {}
    for page in doc:
        for font in page.get_fonts(full=True):
            name = font[3].split('+')[-1]
            if name.startswith(prefix) and name not in orders:
                orders[name] = TTFont(io.BytesIO(doc.extract_font(font[0])[3])).getGlyphOrder()
    return orders


def lines(page, orders):
    """Lines of a page as {'x', 'y', 'font', 'size', 'text'}, with the real letters of the fonts in `orders`."""
    chars = []
    for span in page.get_texttrace():
        order = orders.get(span['font'])
        for code, gid, origin, box in span['chars']:
            real = agl.toUnicode(order[gid]) if order else chr(code)
            chars.append((origin[1], box[0], box[2], span['size'], span['font'], real or chr(code)))
    chars.sort()
    rows, current = [], []
    for char in chars:
        if current and char[0] - current[0][0] > 3:
            rows.append(current)
            current = []
        current.append(char)
    if current:
        rows.append(current)
    out = []
    for row in rows:
        row.sort(key=lambda c: c[1])
        text, end = '', None
        for _, x0, x1, size, _, real in row:
            if end is not None and x0 - end > size * 0.17 and not text.endswith(' '):
                text += ' '
            text, end = text + real, x1
        if text.strip():
            first = next(c for c in row if c[5].strip())
            out.append({'x': first[1], 'y': row[0][0], 'font': first[4], 'size': round(first[3]), 'text': text.strip()})
    return out
