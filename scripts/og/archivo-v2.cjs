/* Desde la raíz: node scripts/og/archivo-v2.cjs
   Requiere Playwright con Chromium, pdftoppm, ffmpeg y las fuentes del proyecto.
   Edición de la incorporación 3b1e6ac. Conserva la música del reel original. */
const {chromium} = require('playwright')
const {execFileSync, spawn} = require('node:child_process')
const fs = require('node:fs')
const {once} = require('node:events')
const {join} = require('node:path')
const {tmpdir} = require('node:os')
const base = 'stories/archivo-programas-reel-v2'
const pdfs = [
  'eupv-programa-autonomicas-1999', 'sumar-galicia-programa-2024',
  'cs-barcelona-municipals-2015', 'mes-per-mallorca-programa-2019',
  'compromis-programa-corts-2015', 'adelante-andalucia-programa-2022',
]
const files = execFileSync('git',['diff-tree','--no-commit-id','--name-only','-r','--diff-filter=A','3b1e6ac'],
  {encoding:'utf8'}).split(/\r?\n/)
const data = path => fs.readFileSync(path).toString('base64')

async function render() {
  const browser = await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH})
  const tmp = fs.mkdtempSync(join(tmpdir(),'electosfera-'))
  try {
    const page = await browser.newPage()
    const covers = pdfs.map((name,i)=>{
      const path = files.find(f=>f.endsWith('/'+name+'.pdf'))
      const out = join(tmp,String(i))
      execFileSync('pdftoppm',['-singlefile','-scale-to','1060','-png',path,out])
      return data(out+'.png')
    })
    await page.evaluate(async ({covers,fonts})=>{
      const images = await Promise.all(covers.map(async src=>{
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
      function cover(i,x,y,h,angle){
        const img=images[i],w=h*img.width/img.height
        c.save()
        c.translate(x,y)
        c.rotate(angle)
        c.shadowColor='#0007'
        c.shadowBlur=30
        c.shadowOffsetY=16
        rect(-w/2-5,-h/2-5,w+10,h+10,white)
        c.shadowColor='transparent'
        c.drawImage(img,-w/2,-h/2,w,h)
        c.restore()
      }
      const clamp=x=>Math.max(0,Math.min(x,1))
      const ease=x=>1-(1-clamp(x))**3
      const cuts=[0,4,8,14,18,22,28,34]
      window.frame=(beat,preview)=>{
        const s=cuts.findLastIndex(t=>t<=beat)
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
        logo(76,214,48)
        type('ARCHIVO   /   0'+(s+1),665,224,25,ink,307,800)
        rect(76,301,894,3,fg)
        const lift=65*(1-ease(t*1.35))
        if(s===0){
          type('59',66,370,353,yellow)
          type('NUEVOS',555,500,105,white,403)
          type('PROGRAMAS',74,774,162,white)
          type('ELECTORALES',74,963,150,yellow)
          ;[3,2,4].forEach((i,j)=>cover(i,519+(j-1)*(235+55*ease(t)+24*p),
            1360+Math.abs(j-1)*18+lift*.36,365,(j-1)*(.13+.12*p)))
        }else if(s===1){
          type('21.826',64,425+lift,299,black)
          type('PROPUESTAS',75,791,142,black)
          type('en 4.154 páginas',78,1010,56,black,870,760)
          for(let j=0;j<24;j++){
            const x=78+37*j,y=1210+Math.sin(j*.42-t*2)*37+160*(1-ease(t-j*.056))
            rect(x,y,34,292,black)
            rect(x+4,y+6,25,278,white)
            rect(x+7,y+24,18,46,black)
          }
        }else if(s===2){
          type('59 PROGRAMAS',75,404,120,fg)
          const rows=[['45','autonómicos'],['13','municipales'],['1','europeo']]
          rows.forEach(([n,label],j)=>{
            const y=617+j*291, k=ease((t-j*.48)*1.6)
            type(n,76,y,134,ink)
            type(label,310+45*(1-k),y+46,59,fg,635,740)
            rect(78,y+226,878,9,'#383838')
            rect(78,y+226,878*n/59*k,9,ink)
          })
          type('14 comunidades',310,784,29,white,600,650)
        }else if(s===3){
          type('DE 1999 A 2024',74,420,135,white)
          for(let j=0;j<2;j++){
            cover(j,292+j*451,991+lift,563,(j?1:-1)*(.095-.065*p))
            type(j?'GALICIA':'C. VALENCIANA',86+j*457,1370,54,yellow,406)
            type(j?'2024':'1999',85+j*457,1462,37,white,380,800)
          }
        }else if(s===4){
          type('ADELANTE ANDALUCÍA   /   2022',76,402,36,black,890,830)
          type('1.679',68,500,270,black)
          type('PROPUESTAS',75,829,128,black)
          cover(5,523,1294+lift*.5,514,-.12+.17*p)
        }else if(s===5){
          cover(5,211,576,315,-.07)
          type('Adelante Andalucía',370,488,39,fg,580,800)
          type('2022   /   PÁG. 32',370,591,31,ink,540,750)
          rect(76,825+lift,894,594,white)
          type('PROPUESTA 137',127,901+lift,32,black,760,850)
          rect(127,971+lift,788*ease(t*1.3),12,yellow)
          ;['Aprobar un plan','de turismo sostenible','del litoral'].forEach((line,j)=>
            type(line,124,1048+lift+j*103,52,black,790,760))
        }else{
          type('¿QUÉ PROPONÍAN',72,468+lift,142,fg)
          type('EN TU TIERRA?',72,666+lift,151,ink)
          type('Consulta las propuestas',77,963,46,fg,880,690)
          type('y los PDF originales.',77,1044,46,fg,880,690)
          rect(76,1250,894,186,ink)
          type('electosfera.es',118,1303,75,black,806,890)
        }
        for(let i=0;i<7;i++){
          rect(76+i*129,1650,116,10,light?'#b89932':'#383838')
          rect(76+i*129,1650,116*(i<s?1:i===s?p:0),10,ink)
        }
        // Barrido corto al final de cada bloque musical.
        if(s<6&&cuts[s+1]-beat<.28){
          const k=1-(cuts[s+1]-beat)/.28
          rect(1080*(1-k),0,1080,1920,ink)
        }
        return canvas.toDataURL(preview?'image/png':'image/jpeg',.98).split(',')[1]
      }
    },{covers,fonts:[
      ['Big',data('node_modules/@fontsource/big-shoulders-display/files/big-shoulders-display-latin-900-normal.woff2'),'900'],
      ['Archivo',data('node_modules/@fontsource-variable/archivo/files/archivo-latin-wght-normal.woff2'),'100 900']
    ]})
    const frame=async (beat,preview=false)=>Buffer.from(await page.evaluate(a=>window.frame(...a),[beat,preview]),'base64')
    if(process.argv.includes('--preview')){
      for(const t of [0,6,12,16,20,24,30]) fs.writeFileSync(join(tmp,'p'+t+'.png'),await frame(t,true))
      execFileSync('ffmpeg',['-loglevel','error','-y',...[0,6,12,16,20,24,30].flatMap(t=>['-i',join(tmp,'p'+t+'.png')]),
        '-filter_complex','hstack=inputs=7,scale=1680:-1','-frames:v','1',join(tmpdir(),'archivo-preview.png')])
      return
    }
    const enc=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','-',
      '-i','stories/sonidos/21-archivo-pulso-124bpm.mp3','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','16','-preset','medium',
      '-g','60','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',base+'.mp4'],{stdio:['pipe','inherit','inherit']})
    const done=once(enc,'close')
    for(let i=0;i<Math.ceil(34*60/124*30);i++){
      if(!enc.stdin.write(await frame(i*124/1800))) await once(enc.stdin,'drain')
    }
    enc.stdin.end()
    if((await done)[0]) throw Error('ffmpeg')
  }finally{
    await browser.close()
    fs.rmSync(tmp,{recursive:true,force:true})
  }
}
render().catch(e=>{console.error(e);process.exitCode=1})

