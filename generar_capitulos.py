from pathlib import Path
import json,html,re
root=Path(__file__).resolve().parent
datos,escenas=json.loads((root/'plan.json').read_text(encoding='utf-8'))
docs=root
def reloj(t):
 ms=round(t*1000)
 return '00:%02d:%02d.%03d'%(ms//60000,ms//1000%60,ms%1000)
items=[]
chapters=[(0,'Introducción')]
guide=[]
for s in escenas:
 t=s['start']
 if s['kind']=='cover':
  i=s['n']
  titulo,autor,_,_,cover,_=map(html.escape,datos[i])
  items.append(f'<button class="track" data-start="{t:.3f}"><span class="index">{i:02}</span><img src="{cover}.jpg" alt=""><span><strong>{titulo}</strong><em>{autor}</em></span><span class="stamp">{reloj(t)[3:8]}</span></button>')
  chapters.append((t,datos[i][0]))
 if s['kind']=='end' or s.get('tag') in ('Comparación A / B','Grabación original'):chapters.append((t,s['h']))
 guide.append((t,s['h']+' · '+s['s']))
def save_vtt(name,rows):
 v=['WEBVTT','']
 for i,(t,title) in enumerate(rows):
  end=rows[i+1][0] if i+1<len(rows) else escenas[-1]['start']+escenas[-1]['d']
  v.extend([reloj(t)+' --> '+reloj(end),html.escape(title),''])
 (docs/name).write_text('\n'.join(v),encoding='utf-8')
save_vtt('capitulos.vtt',chapters)
save_vtt('guia.vtt',guide)
file=docs/'index.html'
text=file.read_text(encoding='utf-8')
text=re.sub(r'<!-- chapters -->.*?<!-- end chapters -->',lambda _: '<!-- chapters -->\n'+'\n'.join(items)+'\n<!-- end chapters -->',text,flags=re.S)
file.write_text(text,encoding='utf-8')
