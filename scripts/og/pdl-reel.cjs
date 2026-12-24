/* Desde la raíz: node scripts/og/pdl-reel.cjs [--preview | --all | --x]
   Reel del programa del PDL para las municipales de 1983 en Alicante (tríptico del Archivo General de la Universidad
   de Alicante, Fondo Archivo de la Democracia, signatura AD_801_019_002).
   Sigue el estilo reciente de scripts/og/cds-reel.cjs con música nueva (ucd_pista.py, estilo synth83).
   Requiere Python 3 con PyMuPDF y NumPy, Playwright con Chromium, ffmpeg y las fuentes del proyecto.
   --preview: las seis escenas en una tira (stories/pdl-1983-reel-escenas.png).
   --all: la tira y el vídeo (stories/pdl-1983-reel.mp4). --x: la tarjeta horizontal (stories/pdl-1983-x.png).
   Las marcas amarillas salen de las cajas de línea de Tesseract (scripts/data/1983/municipales/pdl-alicante-ocr.json),
   en píxeles de una página de 560 px de alto: [x, y, ancho]. La ventana se centra en (left, top + 84) de la página. */
const {chromium} = require('playwright')
const {execFileSync, spawn} = require('node:child_process')
const fs = require('node:fs')
const {once} = require('node:events')
const {join} = require('node:path')
const {tmpdir} = require('node:os')

const cfg = {
  bpm: 118,
  estilo: 'synth83',
  pdf: 'public/1983/municipales/programas/pdl-alicante-programa-8m-1983.pdf',
  logoArchivo: 'public/agradecimientos/archivo-de-la-democracia.png',
  paginas: 6,
  fecha: '8 MAY 1983    /    MUNICIPALES ALICANTE',
  propuestas: '60',
  bloques: '9 apartados',
  pregunta: 'EL PDL?',
  siglas: 'PDL',
  cierre: 'DEL PDL EN ',
  acento: '#4d5a8e',
  zoom: 3.55,
  marca: 8,
  pages: [
    {topic: 'MODELO MUNICIPAL', n: 'MANOS PRIVADAS', lines: ['dejar al sector privado todo', 'lo que no exija acción común'], page: 1, top: 292, left: 138,
      marks: [[40, 363, 211], [24, 370, 227], [24, 379, 227]]},
    {topic: 'CULTURA Y OCIO', n: 'ATRACCIONES', lines: ['crear un Parque de Atracciones', 'y un Palacio de Congresos'], page: 4, top: 304, left: 138,
      marks: [[41, 376, 212], [25, 384, 227], [25, 393, 25]]},
    {topic: 'HACIENDA', n: 'SIN CONTRATAR', lines: ['frenar la «masiva contratación»', 'del Ayuntamiento de izquierda'], page: 5, top: 116, left: 138,
      marks: [[45, 188, 212], [29, 197, 227], [29, 205, 31]]},
    {topic: 'EXPLANADA', n: 'SIN PUESTOS', lines: ['quitar de inmediato la venta', 'ambulante de la Explanada'], page: 6, top: 376, left: 138,
      marks: [[26, 441, 228], [26, 450, 227], [26, 457, 228], [26, 466, 228], [26, 474, 31]]},
  ],
  credito: [
    'CEDIDO POR EL ARCHIVO GENERAL UNIVERSITARIO DE LA UA',
    'Archivo General de la Universidad de Alicante',
    'Fondo Archivo de la Democracia · AD_801_019_002',
  ],
  x: {
    kicker: 'MUNICIPALES ALICANTE   /   8 MAY 1983',
    q2: 'EL PDL EN 1983?',
    sub: '60 propuestas en 9 apartados',
    pie: 'Archivo General de la Universidad de Alicante · Fondo Archivo de la Democracia · AD_801_019_002',
  },
}
const anio = '1983'
const base = 'stories/pdl-1983-reel'
const timeline = {bpm: cfg.bpm, fps: 30, cuts: [0, 4, 12, 20, 28, 36, 40], flips: [], estilo: cfg.estilo}
const data = path => fs.readFileSync(path).toString('base64')

/** Una página del PDF en PNG, con el lado largo de 1680 px (como `pdftoppm -scale-to 1680`). */
function pagina(n, out) {
  execFileSync(process.env.PYTHON || 'python', ['-c', [
    'import sys, pymupdf as fitz',
    'd = fitz.open(sys.argv[1]); p = d[int(sys.argv[2]) - 1]',
    'z = 1680 / max(p.rect.width, p.rect.height)',
    'p.get_pixmap(matrix=fitz.Matrix(z, z)).save(sys.argv[3])',
  ].join('\n'), cfg.pdf, String(n), out])
  return data(out)
}

async function render() {
  const browser = await chromium.launch({executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH})
  const tmp = fs.mkdtempSync(join(tmpdir(), 'electosfera-'))
  try {
    const page = await browser.newPage()
    if (fs.statSync(cfg.pdf).size === 0) throw Error('PDF vacío: ' + cfg.pdf)
    const covers = [1, ...cfg.pages.map(d => d.page)].map(n => pagina(n, join(tmp, n + '.png')))
    const archiveLogo = data(cfg.logoArchivo)
    await page.evaluate(async ({fonts, covers, archiveLogo, timeline, cfg, anio}) => {
      const loadImg = async src => {
        const img = new Image()
        img.src = 'data:image/png;base64,' + src
        await img.decode()
        return img
      }
      const images = await Promise.all(covers.map(loadImg))
      const logoImg = await loadImg(archiveLogo)
      for (const [family, src, weight] of fonts) {
        document.fonts.add(await new FontFace(family, 'url(data:font/woff2;base64,' + src + ')', {weight}).load())
      }
      const canvas = document.createElement('canvas')
      canvas.width = 1080
      canvas.height = 1920
      const c = canvas.getContext('2d', {alpha: false})
      const black = '#0b0b0b', yellow = '#ffd23f', white = '#faf8ef'
      function rect(x, y, w, h, color) {
        c.fillStyle = color
        c.fillRect(x, y, w, h)
      }
      // Alineación por el alto visible de las mayúsculas.
      function type(str, x, y, height, color, max = 895, weight = 0) {
        c.font = (weight || 900) + ' 100px ' + (weight ? 'Archivo' : 'Big')
        const scale = height / c.measureText('H').actualBoundingBoxAscent
        c.save()
        c.translate(x, y + height)
        c.scale(Math.min(scale, max / c.measureText(str).width), scale)
        c.fillStyle = color
        c.fillText(str, 0, 0)
        c.restore()
      }
      const pages = cfg.pages
      function booklet(x, y, h, angle) {
        const w = h * images[0].width / images[0].height
        c.save()
        c.translate(x, y)
        c.rotate(angle)
        c.shadowBlur = 27
        c.shadowColor = '#0009'
        c.shadowOffsetY = 16
        for (let i = 3; i > 0; i--) rect(-w / 2 + i * 6, -h / 2 + i * 4, w, h, i % 2 ? '#b9ad9a' : white)
        c.drawImage(images[0], -w / 2, -h / 2, w, h)
        c.restore()
      }
      const clamp = x => Math.max(0, Math.min(x, 1))
      const ease = x => 1 - (1 - clamp(x)) ** 3
      const cuts = timeline.cuts.map(b => Math.round(b * 60 * timeline.fps / timeline.bpm) * timeline.bpm / (60 * timeline.fps))
      window.frame = (beat, preview) => {
        const s = cuts.findLastIndex(t => t <= beat + 1e-8)
        const t = beat - cuts[s], p = t / (cuts[s + 1] - cuts[s])
        const light = s === 5, fg = light ? black : white, ink = light ? black : yellow
        rect(0, 0, 1080, 1920, light ? yellow : black)
        const logo = (x, y, h) => {
          type('ELECT', x, y, h, fg)
          c.font = '900 100px Big'
          const end = x + c.measureText('ELECT').width * h / c.measureText('H').actualBoundingBoxAscent
          c.beginPath()
          c.arc(end + h * .46, y + h * .52, h * .38, 0, Math.PI * 2)
          c.fillStyle = ink
          c.fill()
          type('SFERA', end + h * .93, y, h, fg)
        }
        if (preview) window.card = {canvas, c, rect, type, logo, images, black, white, yellow, x: {...cfg.x, anio}}
        logo(76, 214, 48)
        type('ARCHIVO   /   ' + anio, 604, 225, 26, ink, 355, 810)
        rect(76, 301, 894, 3, fg)
        const lift = 44 * (1 - ease(t * 1.6))
        if (s === 0) {
          type(cfg.fecha, 77, 385, 32, white, 890, 790)
          type('¿QUÉ PROPONÍA', 71, 503, 145, white)
          type(cfg.pregunta, 69, 710, 167, yellow)
          booklet(320, 1254, 580 + 37 * p, -.115 + .09 * p)
          type(cfg.propuestas, 575, 1067, 183, yellow, 390)
          type('PROPUESTAS', 574, 1296, 52, white, 390)
          type(cfg.bloques, 575, 1403, 30, white, 386, 710)
        } else if (s < 5) {
          const d = pages[s - 1], img = images[s]
          rect(76, 389, 12, 52, cfg.acento)
          type(cfg.siglas + '   /   ' + d.topic, 113, 397, 34, white, 830, 790)
          type(d.n, 68, 518, 215, yellow)
          d.lines.forEach((line, i) => type(line, 76, 825 + i * 83, 52, white, 900, 740))
          // El papel y el subrayado comparten la misma transformación.
          c.save()
          c.translate(527, 1286)
          c.rotate((s % 2 ? 1 : -1) * (.033 - .023 * p))
          const z = cfg.zoom + .08 * p
          c.scale(z, z)
          c.beginPath()
          c.rect(-460 / z, -218 / z, 920 / z, 436 / z)
          c.clip()
          rect(-180, -86, 360, 172, white)
          c.translate(-d.left, -d.top - 84)
          c.drawImage(img, 0, 0, img.width / img.height * 560, 560)
          c.globalCompositeOperation = 'multiply'
          d.marks.forEach(([x, y, w], i) => rect(x, y - 1, w * ease((t - .48 - i * .44) * 1.3), cfg.marca, '#ffe04e'))
          c.restore()
          type('TRÍPTICO ORIGINAL   /   PANEL ' + String(d.page).padStart(2, '0') + ' DE ' + cfg.paginas, 76, 1567, 24, white, 890, 760)
        } else {
          type('LAS ' + cfg.propuestas + ' PROPUESTAS', 72, 399 + lift, 115, black)
          type(cfg.cierre + anio, 72, 564 + lift, 121, black)
          booklet(235, 1020, 422, -.09 + .05 * p)
          type('Consulta el', 467, 854, 43, black, 490, 770)
          type('PDF original en', 467, 934, 43, black, 490, 770)
          rect(467, 1040, 505, 118, black)
          type('electosfera.es', 486, 1077, 40, yellow, 467, 850)
          rect(76, 1334, 894, 3, black)
          type(cfg.credito[0], 76, 1388, 22, black, 660, 820)
          type(cfg.credito[1], 76, 1450, 30, black, 660, 750)
          type(cfg.credito[2], 76, 1510, 27, black, 660, 750)
          // Placa blanca con el logotipo del Archivo de la Democracia.
          const bx = 762, by = 1372, bw = 208, bh = 188
          rect(bx, by, bw, bh, '#ffffff')
          c.strokeStyle = black
          c.lineWidth = 4
          c.strokeRect(bx, by, bw, bh)
          const pad = 16
          const scale = Math.min((bw - pad * 2) / logoImg.width, (bh - pad * 2) / logoImg.height)
          const lw = logoImg.width * scale, lh = logoImg.height * scale
          c.drawImage(logoImg, bx + (bw - lw) / 2, by + (bh - lh) / 2, lw, lh)
        }
        for (let i = 0; i < 6; i++) {
          rect(76 + i * 151, 1650, 139, 10, light ? '#b89932' : '#383838')
          rect(76 + i * 151, 1650, 139 * (i < s ? 1 : i === s ? p : 0), 10, ink)
        }
        return canvas.toDataURL(preview ? 'image/png' : 'image/jpeg', .98).split(',')[1]
      }
    }, {covers, archiveLogo, timeline, cfg, anio, fonts: [
      ['Big', data('node_modules/@fontsource/big-shoulders-display/files/big-shoulders-display-latin-900-normal.woff2'), '900'],
      ['Archivo', data('node_modules/@fontsource-variable/archivo/files/archivo-latin-wght-normal.woff2'), '100 900'],
    ]})
    if (process.argv.includes('--x')) {
      const png = await page.evaluate(require('./x-card.cjs'), false)
      fs.writeFileSync('stories/pdl-1983-x.png', Buffer.from(png, 'base64'))
      return
    }
    const frame = async (beat, preview = false) => Buffer.from(await page.evaluate(a => window.frame(...a), [beat, preview]), 'base64')
    const muestras = [2, 8, 16, 24, 32, 38]
    if (process.argv.includes('--preview') || process.argv.includes('--all')) {
      for (const t of muestras) fs.writeFileSync(join(tmp, 'p' + t + '.png'), await frame(t, true))
      execFileSync('ffmpeg', ['-loglevel', 'error', '-y', ...muestras.flatMap(t => ['-i', join(tmp, 'p' + t + '.png')]),
        '-filter_complex', 'hstack=inputs=6,scale=1740:-1', '-frames:v', '1', base + '-escenas.png'])
      if (!process.argv.includes('--all')) return
    }
    const track = join(tmp, 'pista.wav')
    execFileSync(process.env.PYTHON || 'python', ['scripts/og/ucd_pista.py', track, JSON.stringify(timeline)])
    const enc = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(timeline.fps), '-vcodec', 'mjpeg', '-i', '-',
      '-i', track, '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
      '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium',
      '-g', '60', '-af', 'loudnorm=I=-14:TP=-4:LRA=7,aresample=48000,atrim=duration=' + timeline.cuts.at(-1) * 60 / timeline.bpm, '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', base + '.mp4'], {stdio: ['pipe', 'inherit', 'inherit']})
    const done = once(enc, 'close')
    const pulsos = timeline.cuts[timeline.cuts.length - 1]
    for (let i = 0; i < Math.ceil(pulsos * 60 / timeline.bpm * timeline.fps); i++) {
      if (!enc.stdin.write(await frame(i * timeline.bpm / (60 * timeline.fps)))) await once(enc.stdin, 'drain')
    }
    enc.stdin.end()
    if ((await done)[0]) throw Error('ffmpeg')
  } finally {
    await browser.close()
    fs.rmSync(tmp, {recursive: true, force: true})
  }
}
render().catch(e => { console.error(e); process.exitCode = 1 })
