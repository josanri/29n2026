/* Desde la raíz: node scripts/og/archivo-v6.cjs [--preview]
   Requiere Python 3 con PyMuPDF, Playwright con Chromium, ffmpeg y las fuentes del proyecto.
   Edición de los programas que llegaron después del reel v5: los que añaden los commits de COMMITS y los
   programas completos que sustituyen a una edición de lectura fácil (COMPLETOS). Las cifras salen de los JSON. */
const {chromium} = require('playwright')
const {execFileSync, spawn} = require('node:child_process')
const fs = require('node:fs')
const {once} = require('node:events')
const {join} = require('node:path')
const {tmpdir} = require('node:os')
const base = 'stories/archivo-programas-reel-v6'
const timeline={bpm:124,fps:30,cuts:[0,4,8,14,21,28,34],flips:[2,6,10,12,30,32]}
const COMMITS = ['cbe17e4', '119e467']
const COMPLETOS = ['2023/autonomicas/aragon/programas/psoe', '2023/autonomicas/madrid/programas/mas-madrid',
  '2023/autonomicas/navarra/programas/geroa-bai'].map(key => 'src/data/'+key+'.json')
const files = COMMITS.flatMap(commit => execFileSync('git',['diff-tree','--no-commit-id','--name-only','-r',
  '--diff-filter=A',commit],{encoding:'utf8'}).split(/\r?\n/))
const nuevos = files.filter(file => /^src\/data\/\d{4}\/.*\/programas\/[^/]+\.json$/.test(file))
const programas = [...nuevos, ...COMPLETOS].map(file => ({file,
  json: JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,''))}))
const tipo = file => file.split('/')[3]
const fmt = n => String(n).replace(/\B(?=(\d{3})+$)/g,'.')
const nombres = {aragon:'Aragón',canarias:'Canarias','castilla-y-leon':'Castilla y León',cataluna:'Cataluña',
  'comunitat-valenciana':'C. Valenciana',galicia:'Galicia',madrid:'Madrid',navarra:'Navarra','pais-vasco':'País Vasco'}
const resumen = {
  nuevos: nuevos.length,
  total: programas.length,
  medidas: fmt(programas.reduce((a,p)=>a+p.json.medidas.length,0)),
  paginas: fmt(programas.reduce((a,p)=>a+p.json.paginas,0)),
  tipos: ['autonomicas','generales','municipales','europeas'].map(t =>
    nuevos.filter(file => tipo(file)===t).length),
  completos: COMPLETOS.length,
  comunidades: [...new Set(programas.filter(p=>tipo(p.file)==='autonomicas').map(p=>p.file.split('/')[4]))]
    .map(id => nombres[id] ?? id).sort((a,b)=>a.localeCompare(b,'es')),
  desde: Math.min(...programas.map(p=>+p.file.split('/')[2])),
  hasta: Math.max(...programas.map(p=>+p.file.split('/')[2])),
}
const data = path => fs.readFileSync(path).toString('base64')

async function render() {
  const browser = await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH})
  const tmp = fs.mkdtempSync(join(tmpdir(),'electosfera-'))
  try {
    const page = await browser.newPage()
    const years = {}
    for(const {file} of programas){
      const year=file.split('/')[2]
      years[year]=(years[year]||0)+1
    }
    if(resumen.nuevos!==39||resumen.total!==42) throw Error('Revisar los programas nuevos: '+resumen.nuevos)
    const groups = [
      ['pcc-programa-europeas-1989','erc-programa-cataluna-2021','mas-madrid-programa-madrid-2023'],
      ['eh-bildu-programa-navarra-2015','cup-programa-14f-2021','psoe-programa-marco-municipal-2015'],
      ['pnv-euskadi-berpiztu-2012','cs-programa-27s-2015','pacma-programa-galicia-2016'],
      ['unio-cat-la-forca-del-seny-2015','comuns-programa-14f-2021','cc-de-aqui-en-adelante-2015'],
      ['pnv-euskadi-nos-mueve-2019','psc-programa-cataluna-2017','junts-programa-14f-2021'],
      ['pnv-programa-pais-vasco-2020','psoe-programa-completo-aragon-2023','pp-una-porta-al-futur-2017'],
      ['pnv-programa-marco-9m-2008','euia-programa-1999','geroa-bai-programa-navarra-2023'],
      ['psoe-programa-cyl-2022','pnv-programa-2016-2020','uxgc-cc-gran-canaria-2019'],
      ['pp-101-propostes-2021','pnv-euskadi-puede-2011','eaj-pnv-tu-voz-importa-europeas-2024'],
      ['cc-pnc-lanzarote-2019','psc-soluciones-2015','pp-plan-para-cataluna-2024']
    ]
    const pdfs=execFileSync('git',['ls-files','public'],{encoding:'utf8'}).split(/\r?\n/)
      .filter(path=>path.endsWith('.pdf')&&!path.includes('/originales/'))
    // Primera página de cada PDF a 830 px de alto como mucho, con PyMuPDF.
    const portada='import fitz,sys\np=fitz.open(sys.argv[1])[0]\nz=830/max(p.rect.width,p.rect.height)\n'+
      'p.get_pixmap(matrix=fitz.Matrix(z,z)).save(sys.argv[2])'
    const covers=groups.flat().map((name,i)=>{
      const pdf=pdfs.filter(path=>path.endsWith('/'+name+'.pdf'))
      if(pdf.length!==1) throw Error(name)
      const out=join(tmp,i+'.png')
      execFileSync(process.env.PYTHON||'python',['-c',portada,pdf[0],out])
      return data(out)
    })
    await page.evaluate(async ({years,resumen,fonts,covers,timeline})=>{
      const images=await Promise.all(covers.map(async src=>{
        const img=new Image()
        img.src='data:image/png;base64,'+src
        await img.decode()
        return img
      }))
      for(const [family,src,weight] of fonts){
        document.fonts.add(await new FontFace(family,'url(data:font/woff2;base64,'+src+')',{weight}).load())
      }
      const canvas=document.createElement('canvas')
      canvas.width=1080
      canvas.height=1920
      const c=canvas.getContext('2d',{alpha:false})
      const black='#0b0b0b', yellow='#ffd23f', white='#faf8ef'
      function rect(x,y,w,h,color){
        c.fillStyle=color
        c.fillRect(x,y,w,h)
      }
      // Alineación por el alto visible de las mayúsculas.
      function type(str,x,y,height,color,max=895,weight=0){
        c.font=(weight||900)+' 100px '+(weight?'Archivo':'Big')
        const scale=height/c.measureText('H').actualBoundingBoxAscent
        c.save()
        c.translate(x,y+height)
        c.scale(Math.min(scale,max/c.measureText(str).width),scale)
        c.fillStyle=color
        c.fillText(str,0,0)
        c.restore()
      }
      // Tres portadas iguales en tamaño y tiempo. El relevo cae en el segundo pulso.
      function fan(first,t,scene){
        const changes=timeline.flips.filter(b=>b>cuts[scene]&&b<cuts[scene+1])
        const near=changes.reduce((a,b)=>Math.abs(t+cuts[scene]-a)<Math.abs(t+cuts[scene]-b)?a:b)
        const phase=clamp(.5+(t+cuts[scene]-near+1e-8)/.56)
        first+=3*changes.indexOf(near)
        const turn=Math.PI*phase*phase*(3-2*phase)
        const opening=.205+.035*Math.sin(t*Math.PI/2)
        for(let j=0;j<3;j++){
          const side=j-1
          const img=images[first+j+(phase>=.5?3:0)]
          const w=273,h=388
          c.save()
          c.translate(532+side*337,1366+side*side*20-22*Math.sin(turn))
          c.rotate(side*opening)
          c.scale(Math.max(.02,Math.abs(Math.cos(turn))),1+.035*Math.sin(turn))
          c.shadowBlur=22
          c.shadowOffsetY=12
          c.shadowColor='#0006'
          rect(-w/2-5,-h/2-5,w+10,h+10,white)
          c.shadowColor='transparent'
          const scale=Math.min(w/img.width,h/img.height)
          const iw=scale*img.width,ih=scale*img.height
          c.drawImage(img,-iw/2,-ih/2,iw,ih)
          rect(-w/2,-h/2,w,h,'rgba(0,0,0,'+(.35*Math.sin(turn))+')')
          c.restore()
        }
      }
      const clamp=x=>Math.max(0,Math.min(x,1))
      const ease=x=>1-(1-clamp(x))**3
      const snap=b=>Math.round(b*60*timeline.fps/timeline.bpm)*timeline.bpm/(60*timeline.fps)
      const cuts=timeline.cuts.map(snap)
      timeline.flips=timeline.flips.map(snap)
      window.frame=(beat,preview)=>{
        const s=cuts.findLastIndex(t=>t<=beat+1e-8)
        const t=beat-cuts[s], p=t/(cuts[s+1]-cuts[s])
        const light=s===1||s===4
        const bg=light?yellow:black, fg=light?black:white, ink=light?black:yellow
        rect(0,0,1080,1920,bg)
        const logo=(x,y,h)=>{
          type('ELECT',x,y,h,fg)
          c.font='900 100px Big'
          const end=x+c.measureText('ELECT').width*h/c.measureText('H').actualBoundingBoxAscent
          c.beginPath()
          c.arc(end+h*.46,y+h*.52,h*.38,0,Math.PI*2)
          c.fillStyle=ink
          c.fill()
          type('SFERA',end+h*.93,y,h,fg)
        }
        if(preview) window.card={canvas,c,rect,type,logo,images,black,white,yellow}
        logo(76,214,48)
        type('ARCHIVO   /   0'+(s+1),665,224,25,ink,307,800)
        rect(76,301,894,3,fg)
        const lift=65*(1-ease(t*1.35))
        if(s===0){
          type(String(resumen.nuevos),66,370,353,yellow)
          type('NUEVOS',555,500,105,white,403)
          type('PROGRAMAS',74,774,162,white)
          type('ELECTORALES',74,963,150,yellow)
          fan(0,t,s)
        }else if(s===1){
          type(resumen.medidas,64,425+lift,299,black)
          type('PROPUESTAS',75,791,142,black)
          type('en '+resumen.paginas+' páginas',78,1010,56,black,870,760)
          fan(6,t,s)
        }else if(s===2){
          type(resumen.total+' PROGRAMAS',75,404,120,fg)
          const [aut,gen,mun,eur]=resumen.tipos
          const rows=[[aut,'autonómicos'],[gen,'generales'],[mun,'municipales'],[eur,'europeos'],
            [resumen.completos,'completos, antes en lectura fácil']]
          rows.forEach(([n,label],j)=>{
            const y=578+j*106, k=ease((t-j*.36)*1.6)
            type(String(n),76,y,64,ink)
            type(label,200+45*(1-k),y+17,38,fg,756,740)
            rect(78,y+84,878,7,'#383838')
            rect(78,y+84,878*n/resumen.total*k,7,ink)
          })
          fan(12,t,s)
        }else if(s===3){
          type('AUTONÓMICOS',77,395,45,fg,890,750)
          type(resumen.comunidades.length+' COMUNIDADES',75,499,117,ink)
          const regions=resumen.comunidades, half=Math.ceil(regions.length/2)
          regions.forEach((region,j)=>{
            const row=j%half, x=j<half?78:548, y=736+row*118
            rect(x,y-33,410*ease(t*1.6-row*.16),3,ink)
            type(region,x,y,36,fg,413,710)
          })
        }else if(s===4){
          type('DE '+resumen.desde+' A '+resumen.hasta,74,399,123,black)
          type('Programas por año',78,590,44,black,890,780)
          // Diecisiete años: filas más bajas que en v5 para que quepan sobre la barra de progreso.
          Object.entries(years).forEach(([year,n],j)=>{
            const y=690+j*54
            type(year,78,y,30,black,142,800)
            for(let i=0;i<n;i++){
              const k=ease((t-.04*j-.054*i)*1.6)
              rect(239+i*52,y+34*(1-k),44,34*k,black)
            }
            type(String(n),910,y,30,black,65,800)
          })
        }else{
          type('EXPLORA LOS',72,381+lift,142,fg)
          type(resumen.total+' PROGRAMAS',72,556+lift,151,ink)
          type('Propuestas por temas',77,766,39,fg,880,690)
          type('y los PDF originales.',77,829,39,fg,880,690)
          rect(76,933,894,166,ink)
          type('electosfera.es',118,978,75,black,806,890)
          fan(21,t,s)
        }
        for(let i=0;i<6;i++){
          rect(76+i*151,1650,139,10,light?'#b89932':'#383838')
          rect(76+i*151,1650,139*(i<s?1:i===s?p:0),10,ink)
        }
        // Barrido corto al final de cada bloque musical.
        if(s>1&&s<5&&cuts[s+1]-beat<.28){
          const k=1-(cuts[s+1]-beat)/.28
          rect(1080*(1-k),0,1080,1920,ink)
        }
        return canvas.toDataURL(preview?'image/png':'image/jpeg',.98).split(',')[1]
      }
    },{years,resumen,covers,timeline,fonts:[
      ['Big',data('node_modules/@fontsource/big-shoulders-display/files/big-shoulders-display-latin-900-normal.woff2'),'900'],
      ['Archivo',data('node_modules/@fontsource-variable/archivo/files/archivo-latin-wght-normal.woff2'),'100 900']
    ]})
    const frame=async (beat,preview=false)=>Buffer.from(await page.evaluate(a=>window.frame(...a),[beat,preview]),'base64')
    if(process.argv.includes('--preview')){
      for(const t of [0,5,11,18,25,31]) fs.writeFileSync(join(tmp,'p'+t+'.png'),await frame(t,true))
      execFileSync('ffmpeg',['-loglevel','error','-y',...[0,5,11,18,25,31].flatMap(t=>['-i',join(tmp,'p'+t+'.png')]),
        '-filter_complex','hstack=inputs=6,scale=1620:-1','-frames:v','1',base+'-escenas.png'])
      return
    }
    const track=join(tmp,'pista.mp3')
    execFileSync(process.env.PYTHON||'python',['scripts/og/archivo_pista_v5.py',track,JSON.stringify(timeline)])
    const enc=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','-',
      '-i',track,'-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','16','-preset','medium',
      '-g','60','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',base+'.mp4'],{stdio:['pipe','inherit','inherit']})
    const done=once(enc,'close')
    for(let i=0;i<Math.ceil(34*60/124*30);i++){
      if(!enc.stdin.write(await frame(i*timeline.bpm/(60*timeline.fps)))) await once(enc.stdin,'drain')
    }
    enc.stdin.end()
    if((await done)[0]) throw Error('ffmpeg')
  }finally{
    await browser.close()
    fs.rmSync(tmp,{recursive:true,force:true})
  }
}
render().catch(e=>{console.error(e);process.exitCode=1})
