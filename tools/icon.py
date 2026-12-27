from PIL import Image, ImageDraw, ImageFilter
import random, sys
N=2048
img=Image.new("RGB",(N,N),(244,237,225)); d=ImageDraw.Draw(img); random.seed(5)
for i in range(0,N,6):
    c=random.randint(-6,4); d.line([(0,i),(N,i)],fill=(238+c,230+c,216+c),width=2)
    c=random.randint(-6,4); d.line([(i,0),(i,N)],fill=(240+c,232+c,219+c),width=1)
d.ellipse([N*0.12,N*0.12,N*0.88,N*0.88],fill=(226,233,216))
ol=(78,89,48); sage=(111,134,97); gold=(181,153,95); cream=(255,253,248)
cx=N/2; top=N*0.30; bot=N*0.58; w=N*0.27
# open book: two pages
for s in (-1,1):
    pts=[(cx,top+N*0.03),(cx+s*w,top-N*0.01),(cx+s*w,bot-N*0.03),(cx,bot)]
    d.polygon(pts,fill=cream,outline=ol); d.line(pts+[pts[0]],fill=ol,width=int(N*0.022),joint="curve")
    for k in range(3):
        y=top+N*0.07+k*N*0.055
        d.line([(cx+s*N*0.05,y+N*0.008),(cx+s*(w-N*0.05),y-N*0.008)],fill=sage,width=int(N*0.014))
d.line([(cx,top+N*0.03),(cx,bot)],fill=ol,width=int(N*0.022))
# roots going deeper: tapered curved strands
import math
def strand(x0,y0,dx,dy,bend,w0,steps=40):
    pts=[]
    for i in range(steps+1):
        t=i/steps
        x=x0+dx*t+bend*math.sin(t*math.pi)*0.5
        y=y0+dy*t
        pts.append((x,y,w0*(1-t*0.8)))
    for a,b in zip(pts,pts[1:]):
        d.line([a[:2],b[:2]],fill=gold,width=max(2,int(a[2])))
        r=a[2]/2; d.ellipse([a[0]-r,a[1]-r,a[0]+r,a[1]+r],fill=gold)
rw=N*0.03
strand(cx,bot,0,N*0.22,N*0.03,rw)
strand(cx,bot+N*0.02,-N*0.16,N*0.15,-N*0.05,rw*0.75)
strand(cx,bot+N*0.02,N*0.16,N*0.15,N*0.05,rw*0.75)
strand(cx-N*0.06,bot+N*0.07,-N*0.07,N*0.11,N*0.03,rw*0.45)
strand(cx+N*0.06,bot+N*0.07,N*0.07,N*0.11,-N*0.03,rw*0.45)
img=img.filter(ImageFilter.SMOOTH)
out=sys.argv[1]
for n,s in (("icon-1024",1024),("icon-512",512),("icon-192",192),("apple-touch-icon",180),("favicon-32",32)):
    img.resize((s,s),Image.LANCZOS).save(f"{out}/{n}.png")
