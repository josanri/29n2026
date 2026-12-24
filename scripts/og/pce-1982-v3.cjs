/* Desde la raíz: node scripts/og/pce-1982-v3.cjs
   Requiere Python 3, Playwright con Chromium, pdftoppm, ffmpeg y las fuentes del proyecto.
   Programa del PCE de 1982. Digitalización del Archivo Histórico de CCOO de Andalucía, F39. */
const {chromium} = require('playwright')
const {execFileSync, spawn} = require('node:child_process')
const fs = require('node:fs')
const {once} = require('node:events')
const {join} = require('node:path')
const {tmpdir} = require('node:os')
const base = 'stories/pce-1982-reel-v3'
const timeline={bpm:124,fps:30,cuts:[0,6,11,16,21,26,34],flips:[]}
const pdf='public/1982/generales/programas/pce-programa-28o-1982-lectura.pdf'
const data = path => fs.readFileSync(path).toString('base64')

async function render() {
  const browser = await chromium.launch({executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH})
  const tmp = fs.mkdtempSync(join(tmpdir(),'electosfera-'))
  try {
    const page = await browser.newPage()
    const covers=[1,11,13,29,47].map(n=>{
      const out=join(tmp,String(n))
      execFileSync('pdftoppm',['-f',String(n),'-singlefile','-scale-to','1680','-png',pdf,out])
      return data(out+'.png')
    })
    await page.evaluate(async ({fonts,covers,timeline})=>{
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
      // Posiciones del texto en los escaneos, normalizadas a 560 px de alto.
      const pages=[
        {topic:'EMPLEO',n:'1.000.000',lines:['de empleos nuevos','en cuatro años'],page:11,top:299,
          marks:[[294,373,51],[30,385,255]]},
        {topic:'JORNADA LABORAL',n:'40 HORAS',lines:['semanales en 1983','con la meta de llegar a 35'],page:13,top:26,
          marks:[[50,80,298],[31,93,317]]},
        {topic:'ENSEÑANZA',n:'25 %',lines:['del presupuesto estatal','para enseñanza en cuatro años'],page:29,top:309,
          marks:[[48,376,295],[29,388,314],[29,401,227]]},
        {topic:'OTAN',n:'6 MESES',lines:['para convocar un referéndum','sobre la permanencia en la OTAN'],page:47,top:54,
          marks:[[49,130,295],[30,142,314],[30,154,314]]}
      ]
      function booklet(x,y,h,angle){
        const w=h*images[0].width/images[0].height
        c.save()
        c.translate(x,y)
        c.rotate(angle)
        c.shadowBlur=27
        c.shadowColor='#0009'
        c.shadowOffsetY=16
        for(let i=3;i>0;i--)rect(-w/2+i*6,-h/2+i*4,w,h,i%2?'#b9ad9a':white)
        c.drawImage(images[0],-w/2,-h/2,w,h)
        c.restore()
      }
      const clamp=x=>Math.max(0,Math.min(x,1))
      const ease=x=>1-(1-clamp(x))**3
      const cuts=timeline.cuts.map(b=>Math.round(b*60*timeline.fps/timeline.bpm)*timeline.bpm/(60*timeline.fps))
      window.frame=(beat,preview)=>{
        const s=cuts.findLastIndex(t=>t<=beat+1e-8)
        const t=beat-cuts[s],p=t/(cuts[s+1]-cuts[s])
        const light=s===5, fg=light?black:white, ink=light?black:yellow
        rect(0,0,1080,1920,light?yellow:black)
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
        type('ARCHIVO   /   1982',604,225,26,ink,355,810)
        rect(76,301,894,3,fg)
        const lift=44*(1-ease(t*1.6))
        if(s===0){
          type('28 OCT 1982    /    GENERALES',77,385,32,white,890,790)
          type('¿QUÉ PROPONÍA',71,503,145,white)
          type('EL PCE?',69,710,167,yellow)
          booklet(351,1254,580+37*p,-.115+.09*p)
          type('50',635,1067,183,yellow)
          type('PROPUESTAS',634,1296,52,white,330)
          type('16 apartados',635,1403,30,white,326,710)
        }else if(s<5){
          const d=pages[s-1],img=images[s]
          rect(76,389,12,52,'#d7543e')
          type('PCE   /   '+d.topic,113,397,34,white,830,790)
          type(d.n,68,518,215,yellow)
          d.lines.forEach((line,i)=>type(line,76,825+i*83,52,white,900,740))
          // El papel y el subrayado comparten la misma transformación.
          c.save()
          c.translate(527,1286)
          c.rotate((s%2?1:-1)*(.033-.023*p))
          const z=2.57+.10*p
          c.scale(z,z)
          c.beginPath()
          c.rect(-177,-84,354,168)
          c.clip()
          c.translate(-188,-d.top-84)
          c.drawImage(img,0,0,img.width/img.height*560,560)
          c.globalCompositeOperation='multiply'
          d.marks.forEach(([x,y,w],i)=>rect(x,y-1,w*ease((t-.48-i*.44)*1.3),13,'#ffe04e'))
          c.restore()
          type('PDF ORIGINAL   /   PÁG. '+String(d.page).padStart(2,'0')+' DE 50',76,1567,24,white,890,760)
        }else{
          type('LAS 50 PROPUESTAS',72,399+lift,115,black)
          type('DEL PCE EN 1982',72,564+lift,121,black)
          booklet(258,1020,422,-.09+.05*p)
          type('Consulta el',467,854,43,black,490,770)
          type('PDF original en',467,934,43,black,490,770)
          rect(467,1040,505,118,black)
          type('electosfera.es',486,1077,40,yellow,467,850)
          rect(76,1334,894,3,black)
          type('DIGITALIZACIÓN   /   F39',76,1391,26,black,880,820)
          type('Archivo Histórico de',76,1462,39,black,886,750)
          type('CCOO de Andalucía',76,1531,39,black,886,750)
        }
        for(let i=0;i<6;i++){
          rect(76+i*151,1650,139,10,light?'#b89932':'#383838')
          rect(76+i*151,1650,139*(i<s?1:i===s?p:0),10,ink)
        }
        return canvas.toDataURL(preview?'image/png':'image/jpeg',.98).split(',')[1]
      }
    },{covers,timeline,fonts:[
      ['Big',data('node_modules/@fontsource/big-shoulders-display/files/big-shoulders-display-latin-900-normal.woff2'),'900'],
      ['Archivo',data('node_modules/@fontsource-variable/archivo/files/archivo-latin-wght-normal.woff2'),'100 900']
    ]})
    if(process.argv.includes('--x')){
      const png=await page.evaluate(require('./x-card.cjs'),base.includes('archivo-programas'))
      fs.writeFileSync(base.replace('-reel-', '-x-')+'.png',Buffer.from(png,'base64'))
      return
    }
    const frame=async (beat,preview=false)=>Buffer.from(await page.evaluate(a=>window.frame(...a),[beat,preview]),'base64')
    if(process.argv.includes('--preview')||process.argv.includes('--all')){
      for(const t of [2,9,14,19,24,30]) fs.writeFileSync(join(tmp,'p'+t+'.png'),await frame(t,true))
      execFileSync('ffmpeg',['-loglevel','error','-y',...[2,9,14,19,24,30].flatMap(t=>['-i',join(tmp,'p'+t+'.png')]),
        '-filter_complex','hstack=inputs=6,scale=1740:-1','-frames:v','1',base+'-escenas.png'])
      if(!process.argv.includes('--all')) return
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










