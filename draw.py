import numpy as np,os,sys,json,math,subprocess as sp,time
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter,ImageColor
from functools import lru_cache
songs,S=json.load(open('plan.json'))
W,H=1080,1350;FPS=30;end=sum(s['d'] for s in S);T=round(end*FPS)
def rgb(v):return ImageColor.getrgb('#'+v) if type(v)==str else v
def mix(a,b,r):return tuple(round(v+(w-v)*r) for v,w in zip(rgb(a),rgb(b)))
white=(255,254,251); light=(224,224,227); muted=(197,200,207)
def color(n):return rgb(songs[n][3]) if n>=0 else [(0,0,0),(236,237,248),(255,187,131)][-n]
@lru_cache(None)
def font(size,b=0):
 return ImageFont.truetype('DMSans_'+('700Bold' if b else '400Regular')+'.ttf',size)
def txt(im,x,y,label,size=34,b=0,col=white,anchor='lm',mx=964):
 f=font(size,b)
 while f.getlength(label)>mx and size>20:size-=1;f=font(size,b)
 ImageDraw.Draw(im).text((x,y),label,font=f,fill=rgb(col),anchor=anchor)
def rd(im,xy,rad,c,lin=None,w=1):
 ImageDraw.Draw(im,'RGBA').rounded_rectangle(xy,rad,fill=c,outline=lin,width=w)
@lru_cache(None)
def cover(n):
 return ImageOps.fit(Image.open(songs[n][4]+'.jpg').convert('RGB'),(680,680),method=Image.Resampling.LANCZOS,centering=(.61,.5))
@lru_cache(100)
def thumb(n,w,r=15):
 im=cover(n).resize((w,w),Image.Resampling.LANCZOS)
 m=Image.new('L',(w*2,w*2));ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,w*2-1),r*2,fill=255)
 return im,m.resize((w,w),Image.Resampling.LANCZOS)
def art(im,n,x,y,w,r=15,opacity=1):
 a,m=thumb(n,w,r)
 im.paste(a,(int(x),int(y)),m if opacity>=1 else m.point(lambda z:z*opacity))
def bg(n,kind):
 a=np.array(cover(n).resize((7,7)).resize((108,135),Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(13)),dtype='f')/255.
 y,x=np.mgrid[:135,:108];x=x/108;y=y/135
 cc=lambda u,v,a,b:np.exp(-((x-u)/a)**2-((y-v)/b)**2)[:,:,None]
 c=np.array(color(n))/255
 p=np.array([[.47,.33,.23],[.62,.17,.20],[.45,.29,.18],[.04,.38,.35],[.38,.23,.51],[.52,.16,.13],[.17,.34,.52],[.08,.31,.4],[.54,.15,.33]])[n%9]
 d=np.array([[.08,.24,.43],[.24,.16,.4],[.28,.18,.3],[.11,.25,.41],[.13,.27,.45],[.24,.14,.36],[.22,.16,.45],[.19,.16,.4],[.24,.12,.45]])[n%9]
 b=.056+.20*a+.54*cc(.15,.20,.7,.67)*p+.51*cc(.92,.58,.68,.55)*d+.23*cc(.2,1,.67,.3)*p
 if kind in ('intro','cover'):
  b+=.36*cc(.5,.32,.32,.17)*c-.095*cc(.3,.62,.86,.18)
 else:b+=.06*cc(.45,.36,.56,.36)*c
 b=b*(.90-.24*y[:,:,None]);b=np.clip(b,.035,.65)
 im=Image.fromarray((b*255).astype('uint8')).resize((W,H),Image.Resampling.BICUBIC)
 grain=np.random.default_rng(39).normal(0,1.2,(H,W,1)).astype(np.int16)
 return Image.fromarray(np.clip(np.asarray(im)+grain,0,255).astype('uint8'))
def shadow(im,x,y,w):
 m=Image.new('L',(W,H));ImageDraw.Draw(m).rounded_rectangle((x+4,y+20,x+w-4,y+w+22),32,125)
 im.paste((0,0,0),(0,0,W,H),m.filter(ImageFilter.GaussianBlur(34)))
def envelope(data,w,h):
 x=np.abs(data).mean(axis=1)
 if len(x)<w:x=np.interp(np.linspace(0,len(x)-1,w),np.arange(len(x)),x)
 v=np.maximum.reduceat(x,np.linspace(0,len(x),w,endpoint=False,dtype=int))
 v=.52*v+.48*np.convolve(v,[.25,.5,.25],mode='same')
 return np.clip((v/(np.percentile(v,99.8)+.0001))**.9*h*.49,1,h*.49)
def wm(data,w,h):
 v=envelope(data,w,h)
 mask=Image.new('L',(w,h));d=ImageDraw.Draw(mask)
 for i,a in enumerate(v):d.line((i,h/2-a,i,h/2+a),fill=255)
 return mask
def stamp(im,x,y,m,c):
 im.paste(c,(x,y,x+m.width,y+m.height),m)
def stamp_part(im,x,y,m,c,i,j):
 if j>i:stamp(im,x+i,y,m.crop((i,0,j,m.height)),c)
def label(d):
 v=round(d*100);return f'{v//100}.{v%100:02d}'
def counter(im,t,d,y,dim=False):
 txt(im,1012,y,label(t)+' / '+label(d)+' s',31,0,muted if dim else light,'rm')
def marker(im,x,y,h,c=white):
 d=ImageDraw.Draw(im,'RGBA');x=round(x);d.line((x,y-6,x,y+h+6),(*c,50),10);d.line((x,y-6,x,y+h+6),c,3)
def icon(im,x,y,r):
 d=ImageDraw.Draw(im,'RGBA');d.ellipse((x-r,y-r,x+r,y+r),(255,255,255,18),(255,255,255,90),2)
def bars(im,x,y,t,n=6,col=white,amp=1):
 d=ImageDraw.Draw(im,'RGBA')
 for i in range(n):
  a=round(3+amp*(.5+.5*math.sin(i*1.75+t*14))*(10 if n==6 else 14));u=x+(i-(n-1)/2)*7
  d.rounded_rectangle((u-2,y-a,u+2,y+a),2,col)
def splitline(im,y,a=66,b=1014): ImageDraw.Draw(im,'RGBA').line((a,y,b,y),(255,255,255,41),2)
class Scene:
 def wave(self,im,vec,y,h,regions=[]):
  x=68;w=944;acc=self.c
  m=wm(vec,w,h)
  stamp(im,x,y,m,tuple((*mix((40,41,51),white,.32),)))
  for a,b in regions:
   i,j=[round(k*w*44100/len(vec)) for k in [a,b]]
   rd(im,(x+i,y-3,x+j,y+h+3),10,(*acc,42),(*acc,98),2)
   stamp_part(im,x,y,m,mix(acc,(28,30,48),.3),i,j)
  self.waves.append((y,h,m,[(round(a*w*44100/len(vec)),round(b*w*44100/len(vec))) for a,b in regions]))
 def progress(self,im,k,r,active=True):
  y,h,m,regs=self.waves[k];j=round(m.width*r)
  stamp_part(im,68,y,m,white if active else (180,182,192),0,j)
  for a,b in regs:
   if a<=j<=b and active:rd(im,(68+a,y-3,68+b,y+h+3),10,(*self.c,38),(*self.c,200),2)
   stamp_part(im,68,y,m,self.c,a,min(j,b))
  if active:marker(im,68+j,y,h)
 def __init__(self,j):
  self.j=j;s=self.s=S[j];n=self.n=s['n'];kind=self.kind=s['kind'];self.d=s['d'];c=self.c=color(n);self.waves=[]
  v=self.v=np.load('pieces/%02d.npy'%j)
  self.en=envelope(v,round(self.d*30),100)/50
  im=self.im=bg(n,kind)
  tag=s.get('tag',{'intro':'Mezcla original','pair':'Comparación','cover':'Sample original','out':'Créditos'}.get(kind,''))
  icon(im,101,83,35);txt(im,157,82,tag,36,1,mx=627);txt(im,1013,83,f'{n:02d} / 11' if kind=='cover' else '117.88 BPM',32,0,light,'rm')
  rd(im,(68,146,1012,152),3,(255,255,255,60))
  if kind in ['cover','intro']:
   shadow(im,298,195,484);art(im,n,298,195,484,23)
   txt(im,64,765,s['h'],81,1,mx=949)
   txt(im,66,837,songs[n][1],46,0,light,mx=800);txt(im,1012,838,songs[n][2],36,0,light,'rm')
   txt(im,67,934,s['s'],38,0,mx=945)
   self.wave(im,v,994,207,[s['sel']] if 'sel'in s else [])
   if n:
    a,b=s['sel'];txt(im,68,1257,'Selección   '+str(round((b-a)*1000))+' ms',34,1,c)
   else:txt(im,68,1257,'Discovery   /   Daft Punk',34,1)
  else:
   txt(im,64,240,s['h'],79,1,mx=952);txt(im,67,332,s['s'],38,mx=945)
   if kind in ('grid','end','out'):
    self.wave(im,v,423,202)
    foot=s.get('foot','Dos compases' if kind=='grid' else 'Grabación original')
    txt(im,68,664,foot,32,1,light,mx=651)
    if kind=='grid':
     stems=np.load('pieces/%02d.npz'%j);rows=s['rows'];self.tiles=[];x=313;w=696;top=839;h=424/len(rows)
     rd(im,(39,727,1041,1306),44,(0,0,0,44),(255,255,255,59),2)
     txt(im,70,781,'Capas',34,1)
     d=ImageDraw.Draw(im,'RGBA')
     for z in range(9):
      px=x+w/8*z
      if z<8:txt(im,px+w/16,781,str(z%4+1),30,0,light,'mm')
      d.line((px,818,px,1262),(255,255,255,60 if z%4==0 else 27),2)
     for k,(name,idx,ev) in enumerate(rows):
      y=round(top+h*(k+.5)-8)
      if k:splitline(im,round(top+h*k-8),x,x+w)
      if idx>0:art(im,idx,68,y-28,56,7)
      else:bars(im,96,y,idx,5,color(idx),1.05)
      txt(im,139,y,name,30,1,white,mx=159)
      d.line((x,y,x+w,y),(255,255,255,44),2)
      for a,l in ev:
       px=x+round(a/self.d*w);tw=max(6,round(l/self.d*w)-3);th=int(min(h*.66,85));py=y-th//2
       sl=stems['arr_%d'%k][round(a*44100):round((a+l)*44100)];ma=wm(sl,tw,th)
       rd(im,(px,py,px+tw,py+th),7,(*color(idx),35))
       stamp(im,px,py,ma,mix(color(idx),(27,29,44),.46))
       self.tiles.append((px,py,ma,idx,a,l))
    if kind=='end':
     for k,ix in enumerate(s['ids']):
      x=65+161*(k%6)+81*(k//6);y=779+254*(k//6)
      art(im,ix,x,y,141,14,.38)
      txt(im,x+70,y+183,songs[ix][5],27,1,light,'mm',137)
    if kind=='out':
     rd(im,(52,757,1028,1289),38,(0,0,0,43),(255,255,255,55),2)
     art(im,0,88,805,182,19)
     txt(im,310,851,'Referencia y fragmentos de audio',34,0,light,mx=673)
     txt(im,310,928,'@Nostroah',57,1,c)
     splitline(im,1031,87,990)
     txt(im,90,1100,'Reconstrucción ilustrativa',43,1)
     txt(im,90,1170,'Los cortes y la percusión se recrearon para',36,0,light)
     txt(im,90,1222,'mostrar cómo encajan las once canciones.',36,0,light)
   if kind=='pair':
    q=round(44100*s['split'])
    for k,dat in enumerate([v[:q],v[q:]]):
     y=430+k*362
     regs=[s['mark'][k]] if s.get('mark') and s['mark'][k] else (s.get('marks2',[]) if k else [])
     self.wave(im,dat,y+68,178,regs)
     txt(im,68,y+289,'A' if not k else 'B',31,1,c)
    rd(im,(39,1149,1041,1305),40,(0,0,0,51),(255,255,255,60),2)
    art(im,n,69,1174,106,12);txt(im,205,1201,songs[n][0],38,1,mx=795);txt(im,205,1251,s['foot'],31,0,light,mx=795)
 def frame(self,t):
  s=self.s;d=self.d;r=min(1,t/d);im=self.im.copy();kind=self.kind;c=self.c
  amp=self.en[min(len(self.en)-1,round(t*30))]
  bars(im,101,83,t,6,white,.45+amp)
  rd(im,(68,146,69+int(943*(s['start']+t)/end),152),3,white)
  if kind=='pair':
   for k in (0,1):
    a=s['split']*k;b=s['split'] if not k else d;act=a<=t<b;y=430+362*k;tt=max(0,min(t-a,b-a))
    txt(im,68,y,s['labels'][k],39,1,white if act else muted,mx=681)
    if act:
     rd(im,(798,y-5,811,y+8),7,c);txt(im,1012,y,'Sonando',34,1,c,'rm')
    self.progress(im,k,tt/(b-a),act);counter(im,tt,b-a,y+289,not act)
  else:
   self.progress(im,0,r)
   counter(im,t,d,1257 if kind in ('cover','intro') else 664)
   if kind=='grid':
    cur=313+round(696*r)
    for x,y,m,idx,a,l in self.tiles:
     if cur<=x:continue
     if a<=t<a+l:
      rd(im,(x,y,x+m.width,y+m.height),7,(*color(idx),46),(*color(idx),169),2)
     stamp_part(im,x,y,m,color(idx),0,min(m.width,cur-x))
    marker(im,cur,818,444)
   if kind=='end':
    for k,ix in enumerate(s['ids']):
     x=65+161*(k%6)+81*(k//6);y=779+254*(k//6)
     val=max([min(1,max(0,1-(t-b)/.14)) for n,a,b in s['events'] if n==ix and a<=t]+[0])
     if val:
      sc=round(val*4);rd(im,(x-sc-4,y-sc-4,x+144+sc,y+144+sc),18,(*color(ix),int(239*val)))
      art(im,ix,x-sc,y-sc,141+sc*2,14,.38+.62*val)
      rd(im,(x+48,y+211,x+93,y+217),3,(*color(ix),round(255*val)))
  return im
def still():
 im=Image.new('RGB',(270*5,338*6))
 for j in range(len(S)):
  z=Scene(j);fr=z.frame(z.d*.684);fr.resize((270,338),Image.Resampling.LANCZOS)
  im.paste(fr.resize((270,338),Image.Resampling.LANCZOS),(j%5*270,j//5*338))
 im.save('proof.jpg',quality=94)
def render():
 p=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1350','-r',str(FPS),'-i','-','-i', 'sound.wav','-af',f'atrim=end={end},afade=t=out:st={end-.33}:d=0.32:curve=qsin','-vf' ,'scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','6','-crf','16','-preset','veryfast','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=Daft Punk — Face to Face | 11 canciones en dos compases','-metadata','comment=Análisis musical en español. Reconstrucción ilustrativa. Referencia y fragmentos de audio de @Nostroah (https://x.com/Nostroah/status/2131796004521603208).','face-to-face.mp4'],stdin=sp.PIPE)
 start=time.time();j=-1;prev=None
 for k in range(T):
  t=k/FPS
  if j<0 or j+1<len(S) and t>=S[j+1]['start']:
   j+=1;z=Scene(j);prev=im if k else None;print(k,j,round(time.time()-start,1),flush=True)
  dt=t-S[j]['start'];im=z.frame(dt)
  if prev and dt<.10: im=Image.blend(prev,im,1-.75*(1-dt/.10)**2)
  if t>end-.34: im=Image.blend(im,Image.new('RGB',im.size),1-max(0,(end-t-.04)/.30))
  p.stdin.write(im.tobytes())
 p.stdin.close();assert not p.wait()
if __name__=='__main__':
 if 'render' in sys.argv:render()
 else:still()
