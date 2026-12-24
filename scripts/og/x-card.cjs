// Los dos generadores de reels admiten --x para producir la tarjeta horizontal.
module.exports = function drawCard(archive) {
  window.frame(0,true)
  const {canvas,c,rect,type,logo,images,black,white,yellow}=window.card
  // Un reel puede dar sus textos en window.card.x; sin ellos, los del PCE de 1982.
  const x=window.card.x||{kicker:'GENERALES   /   28 OCT 1982',q2:'EL PCE EN 1982?',sub:'50 propuestas en 16 apartados',
    pie:'Digitalización del Archivo Histórico de CCOO de Andalucía · F39'}
  canvas.width=1600
  canvas.height=900
  rect(0,0,1600,900,black)
  logo(68,52,48)
  type(archive?'ARCHIVO   /   1999–2024':x.kicker,1015,63,29,yellow,515,800)
  rect(68,143,1464,3,white)
  if(archive){
    type('59 NUEVOS',61,214,129,yellow,690)
    type('PROGRAMAS',64,373,117,white,698)
    type('ELECTORALES',64,514,107,white,698)
    type('21.826 propuestas',69,694,44,yellow,692,760)
    images.forEach((img,i)=>{
      const x=833+i%6*119,y=185+Math.floor(i/6)*123
      const k=Math.min(84/img.width,111/img.height)
      rect(x,y,86,113,white)
      c.drawImage(img,x+43-img.width*k/2,y+56-img.height*k/2,img.width*k,img.height*k)
    })
  }else{
    type('¿QUÉ PROPONÍA',61,226,137,white,884)
    type(x.q2||'LA UCD EN '+x.anio+'?',61,408,135,yellow,884)
    type(x.sub,69,655,39,white,875,740)
    const img=images[0],w=588*img.width/img.height
    c.save()
    c.translate(1260,476)
    c.rotate(-.07)
    c.drawImage(img,-w/2,-294,w,588)
    c.restore()
  }
  rect(68,800,1464,2,'#777')
  type(archive?'45 autonómicos   /   13 municipales   /   1 europeo':x.pie,68,834,24,white,1120,680)
  type('electosfera.es',1250,830,28,yellow,282,810)
  return canvas.toDataURL().split(',')[1]
}
