"""Tells «a» from «o» in a text read by OCR, from the shape of the letter in the page image.

All the letters of a document with one font have the same shape. Each word of a line is cut into the
columns with ink; when a word has as many pieces as letters, each «a» and «o» gets its image. The mean
image of each of the two letters is learnt from all the pages, and a letter that clearly has the shape of
the other one changes.
"""
import re

import fitz
import numpy as np

SIZE = 16
FAMILY = {'a': 'a', 'o': 'o', 'á': 'a', 'ó': 'o'}
SWAP = {'a': 'o', 'o': 'a', 'á': 'ó', 'ó': 'á'}


def runs(flags):
    """The (start, end) of each stretch of true values."""
    edges = np.flatnonzero(np.diff(np.concatenate(([0], flags.astype(np.int8), [0]))))
    return list(zip(edges[::2], edges[1::2]))


def shape(ink):
    """The letter without its accent, in a square of SIZE."""
    parts = runs(ink.any(axis=1))
    if not parts:
        return None
    top, bottom = max(parts, key=lambda r: r[1] - r[0])
    body = ink[top:bottom]
    columns = np.flatnonzero(body.any(axis=0))
    body = body[:, columns[0]:columns[-1] + 1].astype(np.float32)
    height, width = body.shape
    if height < 8 or width < 6:
        return None
    grown = np.kron(body, np.ones((SIZE, SIZE), np.float32))
    return grown.reshape(SIZE, height, SIZE, width).mean(axis=(1, 3))


class Glyphs:
    def __init__(self, folder, scale):
        self.folder, self.scale = folder, scale
        self.page, self.image = None, None
        self.samples = []
        self.templates = {}

    def load(self, page):
        if page != self.page:
            pixels = fitz.Pixmap(str(self.folder / f'p{page:03d}.png'))
            self.image = np.frombuffer(pixels.samples, np.uint8).reshape(pixels.height, pixels.width)
            self.page = page
        return self.image

    def find(self, page, tops, y0, y1, x0, x1, text):
        """The (position in the text, sample number) of each «a» and «o» of a line (coordinates at 300 dpi)."""
        s = self.scale
        grey = self.load(page)[max(int((y0 - 3) * s), 0):int((y1 + 3) * s), max(int((x0 - 4) * s), 0):int((x1 + 4) * s)]
        crop = grey < 190
        if crop.any() and np.percentile(grey[crop], 25) > 100:
            crop = grey < 210  # orange ink is lighter: a higher limit keeps the strokes whole
        coloured = bool(crop.any()) and bool(np.percentile(grey[crop], 25) > 100)  # orange headings: another weight
        pieces = runs(crop.any(axis=0))
        words = [(m.start(), m.group()) for m in re.finditer(r'\S+', text)]
        if not words or len(pieces) < len(words):
            return []
        gaps = sorted(range(1, len(pieces)), key=lambda i: pieces[i - 1][1] - pieces[i][0])[:len(words) - 1]
        cuts = [0, *sorted(gaps), len(pieces)]
        found = []
        for (start, word), first, last in zip(words, cuts, cuts[1:]):
            if last - first != len(word):
                continue
            for offset, (left, right) in enumerate(pieces[first:last]):
                if word[offset] in FAMILY:
                    letter = shape(crop[:, left:right])
                    if letter is not None:
                        found.append((start + offset, len(self.samples)))
                        self.samples.append((FAMILY[word[offset]], letter, coloured))
        return found

    def learn(self):
        # The orange text is read much worse: its two letters start from the shapes learnt in the black text.
        for group in (False, True):
            images = np.stack([image for _, image, coloured in self.samples if coloured == group])
            labels = np.array([label for label, _, coloured in self.samples if coloured == group])
            found = self.templates.get(False)
            for _ in range(4):
                if found:
                    distance = {key: ((images - found[key]) ** 2).mean(axis=(1, 2)) for key in 'ao'}
                    labels = np.where(distance['a'] < distance['o'], 'a', 'o')
                found = {key: np.median(images[labels == key], axis=0) for key in 'ao'}
            self.templates[group] = found

    def apply(self, lines):
        changed = 0
        for line in lines:
            text = list(line['text'])
            for position, number in line.pop('letters'):
                read, image, coloured = self.samples[number]
                other = 'o' if read == 'a' else 'a'
                mine, theirs = (((image - self.templates[coloured][k]) ** 2).mean() for k in (read, other))
                if theirs < 0.6 * mine and FAMILY.get(text[position]) == read:
                    text[position] = SWAP[text[position]]
                    changed += 1
            line['text'] = ''.join(text)
        return changed
