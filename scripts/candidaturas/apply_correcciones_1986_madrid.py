"""Correcciones a mano de Madrid 1986 (BOE-A-1986-13136) que `apply_correcciones_1986.py` no puede aplicar.

La corrección del BOE las pone bajo «Congreso», pero esas personas están en las listas del Senado de Madrid.
Se ejecuta después de `apply_correcciones_1986.py`. Se puede repetir.
"""
import json
p='public/1986/generales/datos-electorales/candidaturas.json'
d=json.load(open(p,encoding='utf8'))
M=[p for p in d['provincias'] if p['nombre']=='Madrid'][0]
fix={('Senado',9,'Rodríguez Lurite'):'Rodríguez Lorite',('Senado',11,'Martín Niera'):'Martín Neira',('Senado',17,'Montero Cisneros'):'Montero Rocamora',('Senado',18,'Gu/mán de Dios Gonzalo'):'Guzmán de Dios Gozalo'}
n=0
for c in M['candidaturas']:
    for q in c['titulares']+c['suplentes']+[x for t in c['titulares'] for x in t.get('suplentes',[])]:
        for (cam,o,old),new in fix.items():
            if c['camara']==cam and c['orden']==o and old in q['nombre']:
                q['nombre']=q['nombre'].replace(old,new); n+=1
json.dump(d,open(p,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); open(p,'a',encoding='utf8').write('\n'); print(n)
