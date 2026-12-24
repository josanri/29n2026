/* Desde la raíz:
     node scripts/og/ua-reels.cjs <slug|all> [--preview | --all | --x]
   Reels y tarjetas X de los siete programas cedidos por el Archivo General Universitario de la Universidad de Alicante
   (Fondo Archivo de la Democracia) en diciembre de 2026. Sigue el estilo visual de scripts/og/pdl-reel.cjs.
*/
const {chromium} = require('playwright')
const {execFileSync, spawn} = require('node:child_process')
const fs = require('node:fs')
const {once} = require('node:events')
const {join} = require('node:path')
const {tmpdir} = require('node:os')

const COORDS_PATH = 'C:\\Users\\Usuario\\.gemini\\antigravity\\brain\\1a0d57dc-9987-4283-a391-be80ec8b9801\\scratch\\ua_work\\ua_story_coords.json'
const COORDS = JSON.parse(fs.readFileSync(COORDS_PATH, 'utf8'))

const STORIES = {
  'rse-1977': {
    anio: '1977',
    bpm: 112,
    estilo: '1977',
    pdf: 'public/1977/generales/programas/rse-programa-15j-1977.pdf',
    logoArchivo: 'public/agradecimientos/archivo-de-la-democracia.png',
    paginas: 4,
    etiquetaDoc: 'FOLLETO ORIGINAL',
    fecha: '15 JUN 1977    /    GENERALES',
    propuestas: '33',
    bloques: '4 bloques',
    pregunta: 'RSE EN 1977?',
    siglas: 'RSE',
    cierre: 'DE RSE EN ',
    acento: '#2b6cb0',
    zoom: 2.55,
    marca: 10,
    pagesMeta: [
      {topic: 'PARLAMENTO', n: 'UNICAMERAL', lines: ['una sola cámara de dos secciones', 'elegidas por sufragio universal']},
      {topic: 'CONSTITUCIÓN', n: 'SIN REFERÉNDUM', lines: ['suprimir el referéndum constituyente', 'por su «alto costo y grave imprecisión»']},
      {topic: 'EMPLEO', n: 'OFERTA INMEDIATA', lines: ['resolver el problema del paro', 'con oferta inmediata de trabajo']},
      {topic: 'DERECHOS', n: 'DIVORCIO SÍ', lines: ['divorcio civil, anticonceptivos y', 'rechazo del aborto no terapéutico']},
    ],
    credito: [
      'CEDIDO POR EL ARCHIVO GENERAL UNIVERSITARIO DE LA UA',
      'Archivo General de la Universidad de Alicante',
      'Fondo Archivo de la Democracia · AD_308_059',
    ],
    x: {
      kicker: 'ELECCIONES GENERALES   /   15 JUN 1977',
      q2: 'RSE EN 1977?',
      sub: '33 propuestas en 4 bloques',
      pie: 'Archivo General de la Universidad de Alicante · Fondo Archivo de la Democracia · AD_308_059',
    },
  },
  'aet-alicante-1977': {
    anio: '1977',
    bpm: 112,
    estilo: '1977',
    pdf: 'public/1977/generales/programas/aet-alicante-programa-15j-1977.pdf',
    logoArchivo: 'public/agradecimientos/archivo-de-la-democracia.png',
    paginas: 7,
    etiquetaDoc: 'FOLLETO ORIGINAL',
    fecha: '15 JUN 1977    /    GENERALES ALICANTE',
    propuestas: '25',
    bloques: '5 bloques',
    pregunta: 'LA AET (ORT)?',
    siglas: 'AET',
    cierre: 'DE LA AET EN ',
    acento: '#b91c1c',
    zoom: 2.45,
    marca: 9,
    pagesMeta: [
      {topic: 'RÉGIMEN', n: 'REPÚBLICA', lines: ['elegir entre monarquía o República', 'y anular las leyes franquistas']},
      {topic: 'TRABAJO', n: 'JUBILACIÓN 60', lines: ['40 horas, paro al 100 % y jubilación', 'a los 60 años (55 en las minas)']},
      {topic: 'ECONOMÍA', n: 'BANCA PÚBLICA', lines: ['nacionalizar la banca, las grandes', 'industrias y los monopolios']},
      {topic: 'PAÍS VALENCIANO', n: 'GENERALITAT', lines: ['autogobierno provisional, Estatuto', 'y oficialidad del valenciano']},
    ],
    credito: [
      'CEDIDO POR EL ARCHIVO GENERAL UNIVERSITARIO DE LA UA',
      'Archivo General de la Universidad de Alicante',
      'Fondo Archivo de la Democracia · AD_DT_007_006',
    ],
    x: {
      kicker: 'GENERALES ALICANTE   /   15 JUN 1977',
      q2: 'LA AET EN 1977?',
      sub: '25 propuestas en 5 bloques',
      pie: 'Archivo General de la Universidad de Alicante · Fondo Archivo de la Democracia · AD_DT_007_006',
    },
  },
  'en-bloc-1977': {
    anio: '1977',
    bpm: 112,
    estilo: '1977',
    pdf: 'public/1977/generales/programas/en-bloc-programa-15j-1977.pdf',
    logoArchivo: 'public/agradecimientos/archivo-de-la-democracia.png',
    paginas: 10,
    etiquetaDoc: 'FOLLETO ORIGINAL',
    fecha: '15 JUN 1977    /    PSPV · MCPV',
    propuestas: '42',
    bloques: '15 bloques',
    pregunta: 'EN BLOC?',
    siglas: 'PSPV–MCPV',
    cierre: 'DE EN BLOC EN ',
    acento: '#c81e1e',
    zoom: 2.55,
    marca: 9,
    pagesMeta: [
      {topic: 'CANDIDATURA', n: 'RECHAZADA', lines: ['la Junta Electoral Central excluyó', 'la lista el 19 de mayo de 1977']},
      {topic: 'AUTONOMÍA', n: 'CONCIERTO', lines: ['Generalitat con parlamento propio', 'y concierto económico valenciano']},
      {topic: 'ECOLOGÍA', n: 'NO A COFRENTES', lines: ['paralizar la nuclear de Cofrentes', 'y un plan para salvar la Albufera']},
      {topic: 'LIBERTADES', n: 'DEROGAR LEY', lines: ['derogar los aspectos represivos de', 'la Ley de Peligrosidad Social']},
    ],
    credito: [
      'CEDIDO POR EL ARCHIVO GENERAL UNIVERSITARIO DE LA UA',
      'Archivo General de la Universidad de Alicante',
      'Fondo Archivo de la Democracia · AD_808_004_006',
    ],
    x: {
      kicker: 'GENERALES 1977   /   PSPV · MCPV',
      q2: 'EN BLOC EN 1977?',
      sub: '42 propuestas en 15 bloques',
      pie: 'Archivo General de la Universidad de Alicante · Fondo Archivo de la Democracia · AD_808_004_006',
    },
  },
  'mcpv-oec-1979': {
    anio: '1979',
    bpm: 116,
    estilo: 'synth79',
    pdf: 'public/1979/generales/programas/mcpv-oec-programa-1m-1979.pdf',
    logoArchivo: 'public/agradecimientos/archivo-de-la-democracia.png',
    paginas: 16,
    etiquetaDoc: 'FOLLETO ORIGINAL',
    fecha: '1 MAR 1979    /    GENERALES PAÍS VALENCIÀ',
    propuestas: '38',
    bloques: '5 bloques',
    pregunta: 'MCPV–OEC?',
    siglas: 'MCPV–OEC',
    cierre: 'DE MCPV–OEC EN ',
    acento: '#991b1b',
    zoom: 2.55,
    marca: 9,
    pagesMeta: [
      {topic: 'ESTADO', n: 'REFERÉNDUM', lines: ['referèndum democràtic per elegir', 'entre República i Monarquia']},
      {topic: 'ENERGÍA', n: 'NO A COFRENTES', lines: ['suspendre les obres de la central', 'nuclear de Cofrents']},
      {topic: 'TELEVISIÓN', n: 'TV EN VALENCIÀ', lines: ['emissions diàries d’Aitana en', 'valencià i control democràtic']},
      {topic: 'CONGRESO', n: 'DOS LEYES', lines: ['Projecte de Llei Antifeixista i', 'Llei sobre l’Avortament gratuït']},
    ],
    credito: [
      'CEDIDO POR EL ARCHIVO GENERAL UNIVERSITARIO DE LA UA',
      'Archivo General de la Universidad de Alicante',
      'Fondo Archivo de la Democracia · AD_022_042',
    ],
    x: {
      kicker: 'GENERALES PAÍS VALENCIÀ   /   1 MAR 1979',
      q2: 'MCPV–OEC EN 1979?',
      sub: '38 propuestas en 5 bloques',
      pie: 'Archivo General de la Universidad de Alicante · Fondo Archivo de la Democracia · AD_022_042',
    },
  },
  'pte-ort-1979': {
    anio: '1979',
    bpm: 116,
    estilo: 'synth79',
    pdf: 'public/1979/municipales/programas/pte-ort-programa-3a-1979.pdf',
    logoArchivo: 'public/agradecimientos/archivo-de-la-democracia.png',
    paginas: 17,
    etiquetaDoc: 'FOLLETO ORIGINAL',
    fecha: '3 ABR 1979    /    MUNICIPALES',
    propuestas: '29',
    bloques: '7 bloques',
    pregunta: 'PTE–ORT?',
    siglas: 'PTE–ORT',
    cierre: 'DE PTE–ORT EN ',
    acento: '#1d4ed8',
    zoom: 2.55,
    marca: 9,
    pagesMeta: [
      {topic: 'MUNICIPIOS', n: 'SIN TUTELA', lines: ['revisar los Gobernadores Civiles', 'y acabar con su tutela local']},
      {topic: 'HACIENDA', n: 'UN TERCIO', lines: ['un tercio del gasto público global', 'para los ayuntamientos']},
      {topic: 'SUELO', n: 'SIN RECALIFICAR', lines: ['prohibir pasar suelo industrial o', 'de equipamientos a residencial']},
      {topic: 'COMERCIO', n: 'DEL CAMPO DIRECTO', lines: ['canales directos entre el campo,', 'la pesca y los consumidores']},
    ],
    credito: [
      'CEDIDO POR EL ARCHIVO GENERAL UNIVERSITARIO DE LA UA',
      'Archivo General de la Universidad de Alicante',
      'Fondo Archivo de la Democracia · AD_303_001',
    ],
    x: {
      kicker: 'ELECCIONES MUNICIPALES   /   3 ABR 1979',
      q2: 'PTE–ORT EN 1979?',
      sub: '29 propuestas en 7 bloques',
      pie: 'Archivo General de la Universidad de Alicante · Fondo Archivo de la Democracia · AD_303_001',
    },
  },
  'mcpv-oec-municipales-1979': {
    anio: '1979',
    bpm: 116,
    estilo: 'synth79',
    pdf: 'public/1979/municipales/programas/mcpv-oec-programa-3a-1979.pdf',
    logoArchivo: 'public/agradecimientos/archivo-de-la-democracia.png',
    paginas: 57,
    etiquetaDoc: 'CUADERNO ORIGINAL',
    fecha: '3 ABR 1979    /    MUNICIPALES',
    propuestas: '138',
    bloques: '17 apartados',
    pregunta: 'MCPV–OEC?',
    siglas: 'MCPV–OEC',
    cierre: 'DE MCPV–OEC EN ',
    acento: '#991b1b',
    zoom: 2.55,
    marca: 9,
    pagesMeta: [
      {topic: 'SUELO', n: 'PRECIO AGRÍCOLA', lines: ['expropiar el suelo urbanizable', 'a precio agrícola']},
      {topic: 'VIVIENDA', n: 'INVENTARIO', lines: ['inventariar las viviendas vacías', 'y crear Servicios Municipales']},
      {topic: 'ELECCIONES', n: 'SIN BARRERA', lines: ['suprimir el mínimo del 5 % y', 'triplicar concejales en ciudades']},
      {topic: 'PUEBLOS', n: 'CONCEJO ABIERTO', lines: ['concejo abierto en municipios de', 'menos de 2.000 habitantes']},
    ],
    credito: [
      'CEDIDO POR EL ARCHIVO GENERAL UNIVERSITARIO DE LA UA',
      'Archivo General de la Universidad de Alicante',
      'Fondo Archivo de la Democracia · AD_808_030_002',
    ],
    x: {
      kicker: 'ELECCIONES MUNICIPALES   /   3 ABR 1979',
      q2: 'MCPV–OEC EN 1979?',
      sub: '138 propuestas en 17 apartados',
      pie: 'Archivo General de la Universidad de Alicante · Fondo Archivo de la Democracia · AD_808_030_002',
    },
  },
  'upv-1983': {
    anio: '1983',
    bpm: 118,
    estilo: 'synth83',
    pdf: 'public/1983/autonomicas/comunitat-valenciana/programas/upv-programa-8m-1983.pdf',
    logoArchivo: 'public/agradecimientos/archivo-de-la-democracia.png',
    paginas: 5,
    etiquetaDoc: 'FOLLETO ORIGINAL',
    fecha: '8 MAY 1983    /    CORTS VALENCIANES',
    propuestas: '21',
    bloques: '4 bloques',
    pregunta: 'LA UPV?',
    siglas: 'UPV',
    cierre: 'DE LA UPV EN ',
    acento: '#f0861e',
    zoom: 2.55,
    marca: 9,
    pagesMeta: [
      {topic: 'ENERGÍA', n: 'DESNUCLEARIZAR', lines: ['paralitzar Cofrentes i Ascó i', 'apostar per energies renovables']},
      {topic: 'DERECHOS', n: 'SIN DISCRIMINAR', lines: ['suprimir les discriminacions legals', 'sobre l’homosexualitat']},
      {topic: 'LENGUA', n: 'TV EN VALENCIÀ', lines: ['llei de normalització lingüística', 'i canal de TV de la Generalitat']},
      {topic: 'PAZ', n: 'FUERA DE LA OTAN', lines: ['retirada de l’OTAN i tancament', 'de la base militar d’Aitana']},
    ],
    credito: [
      'CEDIDO POR EL ARCHIVO GENERAL UNIVERSITARIO DE LA UA',
      'Archivo General de la Universidad de Alicante',
      'Fondo Archivo de la Democracia · AD_DT_002_004',
    ],
    x: {
      kicker: 'CORTS VALENCIANES   /   8 MAY 1983',
      q2: 'LA UPV EN 1983?',
      sub: '21 propuestas en 4 bloques',
      pie: 'Archivo General de la Universidad de Alicante · Fondo Archivo de la Democracia · AD_DT_002_004',
    },
  },
}

const data = path => fs.readFileSync(path).toString('base64')

function pagina(pdfPath, n, out) {
  execFileSync(process.env.PYTHON || 'python', ['-c', [
    'import sys, pymupdf as fitz',
    'd = fitz.open(sys.argv[1]); p = d[int(sys.argv[2]) - 1]',
    'z = 1680 / max(p.rect.width, p.rect.height)',
    'p.get_pixmap(matrix=fitz.Matrix(z, z)).save(sys.argv[3])',
  ].join('\n'), pdfPath, String(n), out])
  return data(out)
}

async function renderOne(browser, slug, flags) {
  const spec = STORIES[slug]
  const coords = COORDS[slug]
  const cfg = {
    ...spec,
    pages: spec.pagesMeta.map((m, i) => ({
      ...m,
      page: coords[i].page,
      left: coords[i].left,
      top: coords[i].top,
      marks: coords[i].marks,
    })),
  }
  const anio = cfg.anio
  const base = `stories/${slug}-reel`
  const timeline = {bpm: cfg.bpm, fps: 30, cuts: [0, 4, 12, 20, 28, 36, 40], flips: [], estilo: cfg.estilo}
  const tmp = fs.mkdtempSync(join(tmpdir(), `electosfera-${slug}-`))
  const page = await browser.newPage()
  try {
    if (fs.statSync(cfg.pdf).size === 0) throw Error('PDF vacío: ' + cfg.pdf)
    const covers = [1, ...cfg.pages.map(d => d.page)].map((n, i) => pagina(cfg.pdf, n, join(tmp, `${i}-${n}.png`)))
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
      function booklet(x, y, h, angle, maxW = Infinity) {
        const ratio = images[0].width / images[0].height
        let w = h * ratio
        if (w > maxW) {
          w = maxW
          h = w / ratio
        }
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
          booklet(292, 1254, 580 + 37 * p, -.115 + .09 * p, 395)
          type(cfg.propuestas, 588, 1067, 183, yellow, 382)
          type('PROPUESTAS', 587, 1296, 52, white, 382)
          type(cfg.bloques, 588, 1403, 30, white, 378, 710)
        } else if (s < 5) {
          const d = pages[s - 1], img = images[s]
          rect(76, 389, 12, 52, cfg.acento)
          type(cfg.siglas + '   /   ' + d.topic, 113, 397, 34, white, 830, 790)
          type(d.n, 68, 518, 215, yellow)
          d.lines.forEach((line, i) => type(line, 76, 825 + i * 83, 52, white, 900, 740))
          c.save()
          c.translate(527, 1286)
          c.rotate((s % 2 ? 1 : -1) * (.033 - .023 * p))
          const z = cfg.zoom + .08 * p
          c.scale(z, z)
          c.beginPath()
          c.rect(-460 / z, -218 / z, 920 / z, 436 / z)
          c.clip()
          rect(-200, -100, 400, 200, white)
          c.translate(-d.left, -d.top - 84)
          c.drawImage(img, 0, 0, img.width / img.height * 560, 560)
          c.globalCompositeOperation = 'multiply'
          d.marks.forEach(([x, y, w], i) => rect(x, y - 1, w * ease((t - .48 - i * .44) * 1.3), cfg.marca, '#ffe04e'))
          c.restore()
          type(cfg.etiquetaDoc + '   /   PÁGINA ' + String(d.page).padStart(2, '0') + ' DE ' + cfg.paginas, 76, 1567, 24, white, 890, 760)
        } else {
          type('LAS ' + cfg.propuestas + ' PROPUESTAS', 72, 399 + lift, 115, black)
          type(cfg.cierre + anio, 72, 564 + lift, 121, black)
          booklet(235, 1020, 422, -.09 + .05 * p, 320)
          type('Consulta el', 467, 854, 43, black, 490, 770)
          type('PDF original en', 467, 934, 43, black, 490, 770)
          rect(467, 1040, 505, 118, black)
          type('electosfera.es', 486, 1077, 40, yellow, 467, 850)
          rect(76, 1334, 894, 3, black)
          type(cfg.credito[0], 76, 1388, 22, black, 660, 820)
          type(cfg.credito[1], 76, 1450, 30, black, 660, 750)
          type(cfg.credito[2], 76, 1510, 27, black, 660, 750)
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

    const frame = async (beat, preview = false) => Buffer.from(await page.evaluate(a => window.frame(...a), [beat, preview]), 'base64')
    const muestras = [2, 8, 16, 24, 32, 38]
    if (flags.preview || flags.all) {
      for (const t of muestras) fs.writeFileSync(join(tmp, 'p' + t + '.png'), await frame(t, true))
      execFileSync('ffmpeg', ['-loglevel', 'error', '-y', ...muestras.flatMap(t => ['-i', join(tmp, 'p' + t + '.png')]),
        '-filter_complex', 'hstack=inputs=6,scale=1740:-1', '-frames:v', '1', base + '-escenas.png'])
      console.log(`Preview -> ${base}-escenas.png`)
    }
    if (flags.all) {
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
      if ((await done)[0]) throw Error('ffmpeg failed for ' + slug)
      console.log(`Reel -> ${base}.mp4`)
    }
    if (flags.x) {
      const png = await page.evaluate(require('./x-card.cjs'), false)
      fs.writeFileSync(`stories/${slug}-x.png`, Buffer.from(png, 'base64'))
      console.log(`X card -> stories/${slug}-x.png`)
    }
  } finally {
    await page.close()
    fs.rmSync(tmp, {recursive: true, force: true})
  }
}

async function main() {
  const arg = process.argv[2] || 'all'
  const slugs = arg === 'all' ? Object.keys(STORIES) : [arg]
  const flags = {
    preview: process.argv.includes('--preview'),
    all: process.argv.includes('--all'),
    x: process.argv.includes('--x'),
  }
  const browser = await chromium.launch({executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH})
  try {
    for (const slug of slugs) {
      if (!STORIES[slug]) throw Error('Unknown slug: ' + slug)
      await renderOne(browser, slug, flags)
    }
  } finally {
    await browser.close()
  }
}

main().catch(e => { console.error(e); process.exitCode = 1 })
