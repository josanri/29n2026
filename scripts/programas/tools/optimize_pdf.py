"""Shrink a program PDF before publishing it: recompress its photos and subset its fonts.

Usage: python scripts/optimize_pdf.py ORIGINAL.pdf OPTIMIZED.pdf [MAX_WIDTH_PX] [JPEG_QUALITY]

Images wider than MAX_WIDTH_PX (900 by default, about 155 ppp on an A5 page) are scaled down and
saved as JPEG with JPEG_QUALITY (65 by default). CMYK images are converted to RGB. Images with
transparency are left as they are. Text and vector graphics do not change, so the extractors read
the optimized file the same way as the original.
"""
import io
import sys

import pymupdf
from PIL import Image


def a_imagen(pixmap):
    """Convierte cualquier espacio de color (CMYK, Indexed, ICCBased, Lab…) a RGB o escala de grises."""
    if pixmap.alpha:
        return None, None
    cs = pixmap.colorspace
    if cs is None:
        return None, None
    if cs.name == 'DeviceGray' and pixmap.n == 1:
        return 'L', Image.frombytes('L', (pixmap.width, pixmap.height), pixmap.samples)
    if cs.name != 'DeviceRGB' or pixmap.n != 3:
        pixmap = pymupdf.Pixmap(pymupdf.csRGB, pixmap)
    return 'RGB', Image.frombytes('RGB', (pixmap.width, pixmap.height), pixmap.samples)


def main():
    origen, destino = sys.argv[1], sys.argv[2]
    ancho_max = int(sys.argv[3]) if len(sys.argv) > 3 else 900
    calidad = int(sys.argv[4]) if len(sys.argv) > 4 else 65

    documento = pymupdf.open(origen)
    vistas = set()
    # Nunca tocar las máscaras de transparencia (SMask) referenciadas por otras imágenes.
    for xref in range(1, documento.xref_length()):
        if documento.xref_get_key(xref, 'Subtype') == ('name', '/Image'):
            tipo, val = documento.xref_get_key(xref, 'SMask')
            if tipo == 'xref':
                vistas.add(int(val.split()[0]))
    for pagina in documento:
        for imagen in pagina.get_images(full=True):
            xref, smask = imagen[0], imagen[1]
            if smask:
                vistas.add(smask)
            if xref in vistas or smask:
                continue
            vistas.add(xref)
            pixmap = pymupdf.Pixmap(documento, xref)
            modo, foto = a_imagen(pixmap)
            if foto is None:
                continue
            if foto.width > ancho_max:
                foto = foto.resize((ancho_max, round(foto.height * ancho_max / foto.width)), Image.LANCZOS)
            salida = io.BytesIO()
            foto.save(salida, 'JPEG', quality=calidad, optimize=True, progressive=True)
            pagina.replace_image(xref, stream=salida.getvalue())
    # Las imágenes dentro de un objeto de formulario (Form XObject) no salen en `get_images` de la página
    # (FE de las JONS: 15 de 19 MB). Se recomprimen directamente en su objeto.
    for xref in range(1, documento.xref_length()):
        if xref in vistas or documento.xref_get_key(xref, 'Subtype') != ('name', '/Image'):
            continue
        if documento.xref_get_key(xref, 'SMask')[0] != 'null' or documento.xref_get_key(xref, 'ImageMask')[1] == 'true':
            continue
        vistas.add(xref)
        try:
            pixmap = pymupdf.Pixmap(documento, xref)
        except Exception:
            continue
        modo, foto = a_imagen(pixmap)
        if foto is None:
            continue
        if foto.width > ancho_max:
            foto = foto.resize((ancho_max, round(foto.height * ancho_max / foto.width)), Image.LANCZOS)
        salida = io.BytesIO()
        foto.save(salida, 'JPEG', quality=calidad, optimize=True, progressive=True)
        datos = salida.getvalue()
        if len(datos) >= len(documento.xref_stream_raw(xref)):
            continue
        documento.update_stream(xref, datos, compress=False)
        for clave in ('DecodeParms', 'Decode', 'Intent'):
            documento.xref_set_key(xref, clave, 'null')
        documento.xref_set_key(xref, 'Filter', '/DCTDecode')
        documento.xref_set_key(xref, 'Width', str(foto.width))
        documento.xref_set_key(xref, 'Height', str(foto.height))
        documento.xref_set_key(xref, 'ColorSpace', '/DeviceRGB' if modo == 'RGB' else '/DeviceGray')
        documento.xref_set_key(xref, 'BitsPerComponent', '8')
    documento.subset_fonts()
    documento.ez_save(destino, garbage=4, deflate=True, clean=True)


if __name__ == '__main__':
    main()
