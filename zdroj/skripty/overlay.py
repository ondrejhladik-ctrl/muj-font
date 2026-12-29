from geom import flatn
from PIL import Image,ImageDraw,ImageFont
import numpy as np
def outline_sheet(names,fn,Z=0.62,cols=7,cw=1000,chh=1120,nodes=True):
    rows=(len(names)+cols-1)//cols
    W=int(cols*cw*Z);H=int(rows*chh*Z); im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im); f=ImageFont.truetype('arial.ttf',15)
    for q,g in enumerate(names):
        cs=out[g]; ox=(q%cols)*cw+60; oy=(q//cols)*chh+780
        T=lambda p:((ox+p[0])*Z,(oy-p[1])*Z)
        for y in(0,420,700,-210,-280): d.line([T((-40,y)),T((cw-80,y))],fill=(225,225,235))
        for c in cs: d.line([T(p) for p in flatn(c)]+[T(c[0]['p'])],fill=(40,40,40))
        if nodes:
            for c in cs:
                for nd in c:
                    p=T(nd['p'])
                    for h in('i','o'):
                        if nd[h]: d.line([p,T(nd[h])],fill=(90,160,255))
                    d.rectangle([p[0]-2,p[1]-2,p[0]+2,p[1]+2],fill=(220,0,0))
        d.text((ox*Z-30,(oy-760)*Z),g,fill=(200,0,0),font=f)
    im.save(fn)
L=list(out)
outline_sheet(L[:14],'out/c1.png'); outline_sheet(L[14:28],'out/c2.png'); outline_sheet(L[28:42],'out/c3.png'); outline_sheet(L[42:],'out/c4.png')
