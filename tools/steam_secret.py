# Patch a Gemini edit of ming_steam2 (briefs gone) into the live card, keep its steam, and mosaic the organ.
# usage: python3 tools/steam_secret.py <edit.webp> <out prefix> <cell px> "x,y;x,y;..." (organ polygon in card px)
# writes <out>.webp (mosaic, used in battle) and <out>x.webp (uncensored bonus). Scale .70 / offset (-11,-1) fit the 824x1248 edits.
import numpy as np,sys
from PIL import Image,ImageFilter
from scipy import ndimage as nd
S='/tmp/claude-0/s/587747025641/scratchpad/'
src,out,cell=sys.argv[1],sys.argv[2],int(sys.argv[3])
C=Image.open('web/art/skill/ming_steam2.webp').convert('RGBA');c=np.array(C).astype(float)
new=Image.open(src).convert('RGB');s,dx,dy=.70,-11,-1
P=Image.new('RGB',(560,869),(255,255,255));P.paste(new.resize((round(824*s),round(1248*s)),Image.LANCZOS),(dx,dy));p=np.array(P).astype(float)
d=np.abs(c[...,:3]-p).max(-1)*(c[...,3]>250)
box=np.zeros(d.shape,bool);box[500:700,170:370]=1
m=(d>40)&box
m=nd.binary_closing(m,iterations=4);m=nd.binary_fill_holes(m)
lab,n=nd.label(m);sz=nd.sum(m,lab,range(1,n+1));m=lab==1+np.argmax(sz)
m=nd.binary_dilation(m,iterations=5)
f=np.array(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2.5))).astype(float)[...,None]/255
r=c.copy();r[...,:3]=c[...,:3]*(1-f)+p*f;r[...,3]=np.maximum(c[...,3],f[...,0]*255)
Image.fromarray(r.astype('uint8')).save(out+'x.webp',quality=92)   # uncensored
# organ mask: changed pixels that are not white towel/water and lie below the towel
from PIL import ImageDraw
pts=[tuple(map(int,q.split(','))) for q in sys.argv[4].split(';')]
mk=Image.new('L',(560,869),0);ImageDraw.Draw(mk).polygon(pts,fill=255);org=np.array(mk)>0
YY,XX=np.mgrid[0:869,0:560];below=np.zeros((869,560),bool)
wt=p.min(-1)>180
E=np.zeros(560,int)
for x in range(200,360):
  col=np.nonzero(wt[520:600,x])[0];E[x]=520+(col.max() if len(col) else 0)+3   # towel bottom + its dark outline
E[200:360]=nd.median_filter(E[200:360],size=11)
for x in range(200,360): below[E[x]:,x]=True   # towel lies in front: nothing above its lower edge
org&=below
np.save(S+'org.npy',org)
rng=np.random.default_rng(3);mz=r.copy()
ys,xs=np.nonzero(org);y0,x0=ys.min(),xs.min()
for y in range(y0-cell,ys.max()+1,cell):
  for x in range(x0-cell,xs.max()+1,cell):
    sl=(slice(max(0,y),y+cell),slice(max(0,x),x+cell));cov=org[sl].mean()
    if cov<.12:continue
    col=r[sl][...,:3][org[sl]].mean(0)*(1+rng.normal(0,.06))
    bl=below[sl];mz[sl][bl,:3]=np.clip(col,0,255);mz[sl][bl,3]=255
Image.fromarray(mz.astype('uint8')).save(out+'.webp',quality=92)
z=Image.new('RGB',(3*300,300),(36,28,46))
for i,im in enumerate((c,r,mz)):
  t=Image.fromarray(im.astype('uint8'));bgi=Image.new('RGB',t.size,(36,28,46));bgi.paste(t,(0,0),t);z.paste(bgi.crop((130,440,430,740)),(i*300,0))
z.save(out+'_zoom.jpg')
print(out,org.sum())
