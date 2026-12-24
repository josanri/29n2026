/* Desde la raíz: node scripts/og/archivo-v2.cjs
   Requiere Playwright con Chromium, ffmpeg y las fuentes del proyecto.
   Edición de la incorporación 3b1e6ac. Conserva la música del reel original. */
const {chromium} = require('playwright')
const {execFileSync, spawn} = require('node:child_process')
const fs = require('node:fs')
const {once} = require('node:events')
const {join} = require('node:path')
const {tmpdir} = require('node:os')
const base = 'stories/archivo-programas-reel-v3'
const files = execFileSync('git',['diff-tree','--no-commit-id','--name-only','-r','--diff-filter=A','3b1e6ac'],
  {encoding:'utf8'}).split(/\r?\n/)
const data = path => fs.readFileSync(path).toString('base64')

async function render() {
  const browser = await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH})
  const tmp = fs.mkdtempSync(join(tmpdir(),'electosfera-'))
  try {
    const page = await browser.newPage()
    const years = {}
    for(const file of files){
      if(!/^src\/data\/\d{4}\/.*\/programas\/.*\.json$/.test(file)) continue
      const year=file.split('/')[2]
      years[year]=(years[year]||0)+1
    }
    if(Object.values(years).reduce((a,b)=>a+b,0)!==59) throw Error('Revisar el archivo de programas')
    await page.evaluate(async ({years,fonts})=>{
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
      function sheet(x,y,w,color){
        c.save()
        c.translate(x,y)
        c.scale(w/40,w/40)
        c.fillStyle=color
        c.fill(new Path2D('M0 0 H26 V14 H40 V53 H0 Z M29 0 L40 11 H29 Z'))
        rect(6,23,27,3,black)
        rect(6,31,27,3,black)
        rect(6,39,16,3,black)
        c.restore()
      }
      const clamp=x=>Math.max(0,Math.min(x,1))
      const ease=x=>1-(1-clamp(x))**3
      const cuts=[0,4,8,14,21,28,34]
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
          type('1999 — 2024',78,1210,49,white,890,770)
          for(let j=0;j<59;j++){
            const x=78+j%15*60,y=1324+Math.floor(j/15)*70
            sheet(x,y+10*Math.sin((j%15)*.38-t*3),40,yellow)
          }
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
            rect(78,y+193,878,9,'#383838')
            rect(78,y+193,878*n/59*k,9,ink)
          })
        }else if(s===3){
          type('AUTONÓMICOS',77,395,45,fg,890,750)
          type('14 COMUNIDADES',75,499,117,ink)
          const regions=['Andalucía','Aragón','Asturias','Canarias','Cantabria','Castilla-La Mancha','Cataluña',
            'C. Valenciana','Galicia','Illes Balears','La Rioja','Madrid','Murcia','Navarra']
          regions.forEach((region,j)=>{
            const row=j%7, x=j<7?78:548, y=736+row*118
            rect(x,y-33,410*ease(t*1.6-row*.16),3,ink)
            type(region,x,y,36,fg,413,710)
          })
        }else if(s===4){
          type('DE 1999 A 2024',74,399,123,black)
          type('Programas por año',78,590,44,black,890,780)
          Object.entries(years).forEach(([year,n],j)=>{
            const y=715+j*80
            type(year,78,y,38,black,142,800)
            for(let i=0;i<n;i++){
              const k=ease((t-.05*j-.054*i)*1.6)
              rect(239+i*38,y+43*(1-k),31,43*k,black)
            }
            type(String(n),910,y,37,black,65,800)
          })
        }else{
          type('EXPLORA LOS',72,468+lift,142,fg)
          type('59 PROGRAMAS',72,666+lift,151,ink)
          type('Propuestas por temas',77,963,46,fg,880,690)
          type('y los PDF originales.',77,1044,46,fg,880,690)
          rect(76,1250,894,186,ink)
          type('electosfera.es',118,1303,75,black,806,890)
        }
        for(let i=0;i<6;i++){
          rect(76+i*151,1650,139,10,light?'#b89932':'#383838')
          rect(76+i*151,1650,139*(i<s?1:i===s?p:0),10,ink)
        }
        // Barrido corto al final de cada bloque musical.
        if(s<5&&cuts[s+1]-beat<.28){
          const k=1-(cuts[s+1]-beat)/.28
          rect(1080*(1-k),0,1080,1920,ink)
        }
        return canvas.toDataURL(preview?'image/png':'image/jpeg',.98).split(',')[1]
      }
    },{years,fonts:[
      ['Big',data('node_modules/@fontsource/big-shoulders-display/files/big-shoulders-display-latin-900-normal.woff2'),'900'],
      ['Archivo',data('node_modules/@fontsource-variable/archivo/files/archivo-latin-wght-normal.woff2'),'100 900']
    ]})
    const frame=async (beat,preview=false)=>Buffer.from(await page.evaluate(a=>window.frame(...a),[beat,preview]),'base64')
    if(process.argv.includes('--preview')){
      for(const t of [0,6,12,18,25,30]) fs.writeFileSync(join(tmp,'p'+t+'.png'),await frame(t,true))
      execFileSync('ffmpeg',['-loglevel','error','-y',...[0,6,12,18,25,30].flatMap(t=>['-i',join(tmp,'p'+t+'.png')]),
        '-filter_complex','hstack=inputs=6,scale=1620:-1','-frames:v','1',base+'-escenas.png'])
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



