from tune import *
import os,json
os.makedirs("pieces",exist_ok=True)
B=60/117.88;L=B*8
songs=[
('Face to Face','Daft Punk con Todd Edwards','2001','78E9F8','1a','Daft Punk'),
('House at Pooh Corner','Loggins & Messina','1971','88D9FF','8b','Loggins'),
('All Along the Watchtower','Dave Mason','1974','BCEF83','12b','Mason'),
('Faith in the Families','Poco','1974','FFAE96','13a','Poco'),
('Evil Woman','Electric Light Orchestra','1975','71EFDD','2a','ELO'),
('Body and Soul','Firefall','1982','FFCC72','9a','Firefall'),
('Sometimes a Love Goes Wrong','Carrie Lucas','1979','FFA3CF','4b','Lucas'),
('Jisco Dazz','Herbie Mann','1978','82DFFF','10a','Mann'),
('Silence and I','The Alan Parsons Project','1982','C0AEFF','5d','Silence and I'),
('It Keeps You Runnin’','The Doobie Brothers','1976','FFE287','11a','Doobies'),
('Everybody’s Next One','Steppenwolf','1968','FF9583','7b','Steppenwolf'),
('Old and Wise','The Alan Parsons Project','1982','85ECD7','6d','Old and Wise')]
cuts=[None,(91.17,4.71,92.997,1.252,2),(82.059,2.68,83.417,.817,-1),(86.05,3.74,87.548,.961,-1),(4.074,4.216,6.595,1.005,0),(16.419,3.827,16.669,.137,0),(28.404,2.637,28.9495,.126,-5),(36.646,3.11,37.139,.915,0),(51.786,3.60,53.893,.302,3),(56.562,2.661,57.91,.24,-1),(60.403,2.99,61.548,.302,4),(68.647,3.836,71.102,.48,1)]
def fade(x,a=.003,b=.012):
 x=x.copy()
 for z,t in [(x,a),(x[::-1],b)]:
  k=min(len(x),round(F*t));z[:k]*=(.5-.5*np.cos(np.linspace(0,np.pi,k)))[:,None]
 return x
def norm(x,g=.18):return x*g/(x.std()+1e-8)
def dry(t,d):return clip('ref',t,d)
def sample(n,p=None):
 a,d,b,k,st=cuts[n];x=dry(b,k);v=st if p==None else p
 return pitch(x,v) if v else x
S=[];A=[]
def add(kind,n,title,sub,x,**data):
 j=len(S)
 x=fade(x,.002,.014)
 x=norm(x,.164 if kind!='cover' else .151)
 x=np.tanh(1.18*x)*.79
 S.append(dict(kind=kind,n=n,h=title,s=sub,d=len(x)/F,start=sum(map(len,A))/F,**data))
 A.append(x);np.save('pieces/%02d.npy'%j,x.astype('f'))
def cover(i,sub):
 a,d,b,k,st=cuts[i]
 add('cover',i,songs[i][0],sub,dry(a,d),sel=[b-a,b-a+k],tag='Canción de origen')
def pair(n,title,sub,lab1,lab2,x,y,foot,**kw):
 add('pair',n,title,sub,np.vstack((fade(norm(x)),fade(norm(y)))),split=len(x)/F,labels=[lab1,lab2],foot=foot,**kw)
def layer(n,x,positions,g=.16,label=None):
 return [label or songs[n][5],n,[(t*B,fade(norm(x,g),.0018,.009)) for t in positions]]
def play(layers,d=L):
 v=np.zeros((round(F*d),2),'f')
 for _,n,ev in layers:
  for t,x in ev:
   i=round(t*F)
   if i>=len(v):continue
   v[i:i+len(x)]+=x[:len(v)-i]
 return v
def grid(n,title,sub,layers,tag='Reconstrucción'):
 os.makedirs("pieces",exist_ok=True);np.savez('pieces/%02d.npz'%len(S),*[play([l]) for l in layers])
 add('grid',n,title,sub,play(layers),rows=[[name,ix,[[t,len(x)/F] for t,x in ev]] for name,ix,ev in layers],tag=tag)
def combine(label,n,*layers):
 return [label,n,sorted(sum([l[2] for l in layers],[]),key=lambda e:e[0])]
def original(t=0,d=L):return clip('1d',9.103+t,d)
def stretch(x,d):return sig.resample(x,round(d*F),axis=0)
# Rhythm section
rng=np.random.default_rng(21)
t=np.arange(round(F*.33))/F
kick=np.sin(2*np.pi*(51*t+2.28*(1-np.exp(-t*39))))*np.exp(-t*15)
noise=lambda f:sig.sosfilt(sig.butter(2,f,btype='highpass',fs=F,output='sos'),rng.normal(size=len(t)))
hat=noise(7100)*np.exp(-t*42)
clap=(noise(1300)*np.exp(-t*20)+.25*np.sin(2*np.pi*172*t)*np.exp(-t*26))
stereo=lambda z:np.stack([z,z],1).astype('f')
br=stretch(sample(7),B*2)
drums=[layer(7,br,[0,2,4,6],.06,'Jisco Dazz'),layer(-1,stereo(kick),range(8),.082,'Bombo'),layer(-2,stereo(clap[:8700]),[1,3,5,7],.059,'Caja'),layer(-1,stereo(hat[:4400]),np.arange(.5,8,1),.023,'Hi-hat')]
elo=sample(4)
g1=combine('ELO',4,layer(4,elo[:round(B*F)],[0],.124),layer(4,elo[round(.25*F):round(.504*F)],[1.5],.13),layer(4,elo[round(.77*F):round(.898*F)],[3.75],.11),layer(4,elo,[4],.12))
g2=combine('Firefall',5,layer(5,sample(5,0)[:round(.083*F)],[.5],.115),layer(5,sample(5,-5),[.75,2.75,3.5],.117),layer(5,sample(5,-2)[:round(.115*F)],[3.25],.105),layer(5,sample(5,-3),[4.5],.11))
g3=layer(6,sample(6),[1],.133,'Lucas')
guit=[g1,g2,g3]
tail=[layer(2,sample(2),[6],.086),layer(3,sample(3),[6],.083),layer(1,sample(1),[7],.117)]
stack=[layer(n,sample(n),[2.5],v) for n,v in zip([8,9,10],[.094,.072,.069])]
reply=layer(11,sample(11),[3],.127)
body=guit+drums+stack+[reply]+tail
echo=layer(1,sample(1)[round(F*B):],[0],.09)
ids=[4,5,6,7,8,9,10,11,2,3,1]
def mosaic(title,sub,ls,sound,tag,foot):
 events=[]
 for _,n,ev in ls:
  for t,x in ev:
   if n<=0:continue
   events.append([n,t,min(L,t+(0.135 if n==7 else len(x)/F))])
   if n==7:events.append([n,t+B,t+B+.12])
 add('end',0,title,sub,sound,ids=ids,events=events,tag=tag,foot=foot)
add('intro',0,'Face to Face','¿Dice «Face to Face» o «Christopher Robin»?',original(),tag='11 canciones en dos compases',sel=[7*B,L])
cover(1,'Escucha el nombre que canta después de «days of».')
pair(1,'¿Qué dice la voz?','Dos semitonos arriba y aparece el título.','«Christopher Robin»','¿Ya suena a «Face to Face»?',np.vstack([fade(sample(1,0))]*2),play([layer(1,sample(1),[0,4],.143)]+drums),'Loggins & Messina   /   Corte de voz',marks2=[[0,1.11],[B*4,B*4+1.11]])
cover(2,'Esta guitarra entra justo antes de la voz.')
cover(3,'Este acorde de Poco se suma a la guitarra.')
grid(1,'El final del loop','Primero el acorde. Un tiempo después, la voz.',[layer(n,sample(n),pos,g) for n,pos,g in [(2,[0,4],.09),(3,[0,4],.09),(1,[1,5],.119)]])
cover(4,'Escucha el rasgueo después de «Evil Woman».')
pair(4,'Un acorde, dos cortes','Fíjate en la segunda nota de la guitarra.','Acorde de un segundo','Solo la segunda nota',np.vstack([fade(elo)]*2),play([layer(4,elo[round(F*.25):round(F*.504)],[0,1,2,3])],4*B),'Electric Light Orchestra   /   254 ms',mark=[[.25,.504],None])
cover(5,'Una sola nota sirve para tocar toda una línea.')
grid(5,'Una nota, cuatro alturas','Bajamos el tono dos, tres y cinco semitonos.',[layer(5,sample(5,p),ts,.13,l) for p,ts,l in [(0,[0,.75],'Original'),(-2,[2,2.75],'−2'),(-3,[4,4.75],'−3'),(-5,[6,6.75],'−5')]],'Cambio de tono')
cover(6,'Ese brillo agudo dura apenas 126 milisegundos.')
grid(4,'Tres guitarras','Lucas entra justo en el segundo tiempo.',guit)
cover(7,'Escucha los dos golpes dentro del recuadro.')
pair(7,'Un poco más lento','Al alargar el corte, la batería encaja en el loop.','Original   /   915 ms','Ajustado   /   1 018 ms',np.vstack([fade(sample(7))]*2),np.vstack([fade(br)]*2),'Herbie Mann   /   Dos tiempos')
grid(7,'La batería crece','En el segundo compás entra la caja de ritmos.',[drums[0]]+[[l,n,[(t,x) for t,x in v if t>=B*4]] for l,n,v in drums[1:]])
grid(4,'Todavía falta algo','Escucha el hueco al final de cada compás.',guit+[drums[0],combine('Percusión',-1,*drums[1:])])
cover(8,'Subimos esta sílaba tres semitonos.')
cover(9,'Esta segunda voz baja un semitono.')
cover(10,'La guitarra, cuatro semitonos arriba, remata el golpe.')
grid(8,'Tres en un solo golpe','Primero por separado. Después, los tres a la vez.',[layer(n,sample(n),[i,3,4.5,6,7],v) for i,(n,v) in enumerate(zip([8,9,10],[.094,.072,.069]))])
cover(11,'En el mismo disco de Parsons está la respuesta.')
grid(11,'Pregunta y respuesta','«Old and Wise» contesta medio tiempo después.',[layer(n,sample(n),[0,2,4,6],v) for n,v in zip([8,9,10],[.094,.072,.069])]+[layer(11,sample(11),[.5,2.5,4.5,6.5],.127)])
ls=guit+stack+[reply]+tail+[echo]
mosaic('Sin batería','Sigue las portadas para escuchar cada entrada.',ls,play(ls),'Reconstrucción','10 canciones   /   Dos compases')
mosaic('Las 11 canciones','La batería de Herbie Mann completa el ritmo.',body+[echo],play(body+[echo]),'Reconstrucción','Con percusión añadida')
pair(0,'¿Qué cambia?','Compara la batería y el peso de las voces.','Reconstrucción','Grabación de Daft Punk',play(body),original(L),'Daft Punk con Todd Edwards   /   Discovery',tag='Comparación A / B')
add('intro',0,'Face to Face','¿Qué escuchas ahora al final del loop?',original(2*L),tag='Grabación original',sel=[7*B,L])
json.dump([songs,S],open('plan.json','w'),ensure_ascii=False,indent=2)
wav.write('sound.wav',F,np.vstack(A).astype('f'));print(len(S),sum(len(x)/F for x in A))
