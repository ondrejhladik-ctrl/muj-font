# every encoded glyph of the built fonts vs. the design outlines
import json,sys; sys.path.insert(0,'.')
from geom import flatn
from PIL import Image,ImageDraw,ImageChops,ImageFont,ImageFilter
import numpy as np
G=json.load(open('out/font.json'))['glyphs']; Z=0.3
def full(n):
    g=G[n]; cs=list(g['c'])
    for r,dx,dy in g['refs']: cs+=[[{k:([q[k][0]+dx,q[k][1]+dy] if q[k] else None) for k in q} for q in c] for c in full(r)]
    return cs
for e in('otf','ttf'):
    f=ImageFont.truetype('out/build/MujFont-Regular.'+e,300,layout_engine=ImageFont.Layout.BASIC); bad=[];n=0
    for nme,g in G.items():
        if not g['uni']: continue
        n+=1; im=Image.new('1',(480,460),0)
        for c in full(nme):
            t=Image.new('1',im.size,0); ImageDraw.Draw(t).polygon([(60+x*Z,330-y*Z) for x,y in flatn(c)],fill=1); im=ImageChops.logical_xor(im,t)
        a=Image.new('L',im.size,0); ImageDraw.Draw(a).text((60,330),chr(g['uni']),font=f,fill=255,anchor='ls')
        d=ImageChops.logical_xor(im,a.point(lambda v:255 if v>127 else 0).convert('1')).convert('L').filter(ImageFilter.MinFilter(3))
        if np.asarray(d).sum()>255*2: bad.append((nme,int(np.asarray(d).sum()/255)))
        if abs(f.getlength(chr(g['uni']))-g['adv']*Z)>0.6: bad.append((nme,'adv',f.getlength(chr(g['uni'])),g['adv']*Z))
    print(e,n,'glyphs checked, differences:',bad)
