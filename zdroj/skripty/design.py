# clean outlines -> full glyph set, metrics, kerning classes -> out/font.json
import json,sys,math,copy; sys.path.insert(0,'.')
import numpy as np
import space; from space import profile,YS,INF,STEP
from geom import flatn
G=space.G
def xf(cs,f): 
    cs=copy.deepcopy(cs)
    for c in cs:
        for n in c:
            for q in('p','i','o'):
                if n[q]: n[q]=[round(v) for v in f(n[q])]
    return cs
def rev(cs):
    o=[]
    for c in cs: o.append([{'p':n['p'],'i':n['o'],'o':n['i']} for n in reversed(c)])
    return o
def rect(x,y,w,h): return [[{'p':p,'i':None,'o':None} for p in([x,y],[x,y+h],[x+w,y+h],[x+w,y])]]
def box(cs):
    P=[p for c in cs for p in flatn(c)]; X=[p[0] for p in P]; Y=[p[1] for p in P]; return min(X),min(Y),max(X),max(Y)
# ---------- sidebearings (optical values at half strength + rhythm constant, hand-tuned) ----------
SB={'A':(22,24),'B':(32,44),'C':(44,34),'D':(32,45),'E':(32,42),'F':(32,28),'G':(44,36),'H':(32,32),'I':(32,32),'J':(30,26),'K':(32,28),'L':(32,30),
'M':(32,32),'N':(32,28),'O':(44,44),'P':(32,34),'Q':(44,44),'R':(32,30),'S':(42,42),'T':(30,30),'U':(34,34),'V':(22,22),'W':(22,22),'X':(28,28),'Y':(22,22),'Z':(40,40),
'a':(30,20),'b':(8,33),'c':(34,24),'d':(34,22),'e':(34,27),'f':(26,8),'g':(32,22),'h':(24,21),'dotlessi':(28,24),'i':(28,24),'dotlessj':(-40,44),'j':(-40,44),'k':(24,24),'l':(24,22),
'm':(30,21),'n':(30,21),'o':(34,34),'p':(27,32),'q':(32,22),'r':(30,24),'s':(31,31),'t':(22,26),'u':(22,22),'v':(18,17),'w':(18,17),'x':(24,24),'y':(18,17),'z':(34,34),
'exclam':(48,48),'period':(36,36),'comma':(38,38),'parenleft':(40,24),'parenright':(24,40),'braceleft':(26,24),'braceright':(24,26)}
FIG=610      # width of every figure
glyphs={}   # name -> {'c':contours,'refs':[[name,dx,dy]],'adv':,'uni':}
def put(name,cs,l,r,uni=None,refs=None):
    b=box(cs); dx=l-b[0]; glyphs[name]={'c':xf(cs,lambda p:(p[0]+dx,p[1])),'refs':refs or [],'adv':round(b[2]-b[0]+l+r),'uni':uni}
for g,(l,r) in SB.items():
    uni={'dotlessi':0x131,'dotlessj':0x237,'exclam':33,'period':46,'comma':44,'parenleft':40,'parenright':41,'braceleft':123,'braceright':125}.get(g) or ord(g)
    if g in('comma',): cs=xf(G[g],lambda p:(p[0],p[1]+1))       # -50..90
    else: cs=G[g]
    if g in('i','dotlessi') : pass
    put(g,cs,l,r,uni)
# ---------- accents, drawn at lowercase height (bottom = x-height + 1 module = 490) ----------
def at(cs,y,x=0):  # centre on x, bottom on y
    b=box(cs); return xf(cs,lambda p:(p[0]-(b[0]+b[2])/2+x,p[1]-b[1]+y))
acute=G['acute']; caron=G['caron']
# caron: make it exactly symmetric
def sym(cs):
    b=box(cs); m=(b[0]+b[2])/2; c=cs[0]; n=len(c); o=copy.deepcopy(c)
    mir=lambda p:[2*m-p[0],p[1]]
    for nd,k in zip(o,range(n)):
        best=min(c,key=lambda q:math.dist(mir(q['p']),nd['p']))
        for a,bk in(('p','p'),('i','o'),('o','i')):
            if nd[a] and best[bk]: w=mir(best[bk]); nd[a]=[(nd[a][0]+w[0])/2,(nd[a][1]+w[1])/2]
    return [o]
caron=sym(caron)
def scale(cs,s): return [[{q:([v*s for v in n[q]] if n[q] else None) for q in('p','i','o')} for n in c] for c in cs]
ACC={}
ACC['acute']=at(acute,490)
ACC['grave']=at(rev(xf(acute,lambda p:(-p[0],p[1]))),490)
ACC['caron']=at(caron,490)
ACC['circumflex']=at(rev(xf(caron,lambda p:(p[0],-p[1]))),490)
ACC['ring']=at(G['ring'],490)
d=scale(G['period'],0.8); ACC['dieresis']=at(xf(d,lambda p:(p[0]-84,p[1]))+xf(d,lambda p:(p[0]+84,p[1])),490)
ACC['dotaccent']=at(G['period'],490)
ACC['hungarumlaut']=at(xf(acute,lambda p:(p[0]-72,p[1]))+xf(acute,lambda p:(p[0]+72,p[1])),490)
comma0=G['comma']
ACC['caron.alt']=at(comma0,560)           # d' t' l' : the user's comma hung from cap height
SPU={'acute':0xB4,'grave':0x60,'caron':0x2C7,'circumflex':0x2C6,'ring':0x2DA,'dieresis':0xA8,'dotaccent':0x2D9,'hungarumlaut':0x2DD}
for n,cs in ACC.items():
    glyphs[n]={'c':cs,'refs':[],'adv':0,'uni':SPU.get(n)}
    b=box(cs); w=round(b[2]-b[0]+70); dx=round(w/2)
    glyphs[n]={'c':xf(cs,lambda p:(p[0]+dx,p[1])),'refs':[],'adv':w,'uni':SPU.get(n),'cx':dx}
# optical centre of each base (in unshifted glyph coordinates)
CX={'A':385,'C':385,'D':350,'E':285,'G':385,'I':175,'L':175,'N':385,'O':371,'R':330,'S':266,'T':315,'U':385,'Y':315,'Z':280,'W':595,
 'a':270,'c':245,'e':245,'dotlessi':140,'l':175,'n':280,'o':245,'r':215,'s':228,'u':280,'y':262,'z':210,'w':402}
def org(g):  # x shift that was applied to the base
    return glyphs[g]['c'][0][0]['p'][0]-(G[g][0][0]['p'][0])
def comp(name,base,acc,uni):
    up=base[0].isupper(); dy=280 if up or base=='l' else 0
    sh=org(base)
    tilt={'acute':26,'grave':-26,'hungarumlaut':20}.get(acc,0)
    if base=='dotlessi' and acc in('acute','grave'): tilt=int(math.copysign(18,tilt))
    glyphs[name]={'c':[],'refs':[[base,0,0],[acc,round(CX[base]+sh+tilt-glyphs[acc]['cx']),dy]],'adv':glyphs[base]['adv'],'uni':uni,'base':base}
import unicodedata
AC={'acute':0x301,'grave':0x300,'caron':0x30C,'circumflex':0x302,'ring':0x30A,'dieresis':0x308,'dotaccent':0x307,'hungarumlaut':0x30B}
WANT='ÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ ÄĹĽŔÔ ËÏÖÜŸ ÀÈÌÒÙ ÂÊÎÛ ŐŰ ĆŃŚŹŻ Å ĊĠĖ ẀẂẄŴ ŶẎỲ ŜĜĈ ÑÃÕ'.replace(' ','')
SUF={v:k for k,v in AC.items()}
made=[]
for ch in WANT+WANT.lower():
    dec=unicodedata.normalize('NFD',ch)
    if len(dec)!=2 or ord(dec[1]) not in SUF: continue
    b,acc=dec[0],SUF[ord(dec[1])]
    if b in 'gG' and b=='g': continue
    base={'i':'dotlessi','j':'dotlessj'}.get(b,b)
    nm=b+acc
    if ch in 'ďťľĽ': continue
    comp(nm,base,acc,ord(ch)); made.append(ch)
# apostrophe carons
def alt(name,base,x,uni,r):
    sh=org(base); xx=x+sh; glyphs[name]={'c':[],'refs':[[base,0,0],['caron.alt',round(xx-35),0]],'adv':max(glyphs[base]['adv'],round(xx+70+r)),'uni':uni,'base':base}
alt('dcaron','d',540,0x10F,24); alt('tcaron','t',262,0x165,26); alt('lcaron','l',297,0x13E,24); alt('Lcaron','L',402,0x13D,30)
made+=list('ďťľĽ')
# i with dot
comp('Idotaccent','I','dotaccent',0x130)
# ---------- punctuation built from the user's own parts ----------
per=G['period']; com=xf(G['comma'],lambda p:(p[0],p[1]+1)); cu=lambda cs,dx,dy:xf(cs,lambda p:(p[0]+dx,p[1]+dy))
rot=lambda cs:xf(cs,lambda p:(70-p[0],-p[1]))
def q(y): return cu(com,0,y)               # comma mark, y = shift
put('colon',per+cu(per,0,280),36,36,58)
put('semicolon',cu(com,0,0)+cu(per,-35,280),38,38,59)
put('ellipsis',per+cu(per,220,0)+cu(per,440,0),36,36,0x2026)
put('periodcentered',cu(per,0,280 if False else 175),36,36,0xB7)
put('bullet',cu(scale(per,1.5),0,245),40,40,0x2022)
put('hyphen',rect(0,175,245,70),38,38,45); put('uni00AD',rect(0,175,245,70),38,38,0xAD)
put('endash',rect(0,175,420,70),38,38,0x2013); put('emdash',rect(0,175,770,70),38,38,0x2014)
put('underscore',rect(0,-140,500,70),0,0,95)
put('exclamdown',rev(rev(xf(G['exclam'],lambda p:(140-p[0],420-p[1])))),48,48,0xA1)
T9=610; T6=650-0
put('quotesingle',q(T9),38,38,39); put('quotedbl',q(T9)+cu(com,130,T9),38,38,34)
put('quoteright',q(T9),38,38,0x2019); put('quotedblright',q(T9)+cu(com,130,T9),38,38,0x201D)
left=cu(rot(com),0,650)                    # rotated: round end up
put('quoteleft',left,38,38,0x2018); put('quotedblleft',left+cu(left,130,0),38,38,0x201C)
put('quotesinglbase',com,38,38,0x201A); put('quotedblbase',com+cu(com,130,0),38,38,0x201E)
import digits
for i,n in enumerate('zero one two three four five six seven eight nine'.split()):   # tabular lining figures
    b=box(digits.D[n]); l=round((FIG-(b[2]-b[0]))/2); put(n,digits.D[n],l,FIG-round(b[2]-b[0])-l,48+i)
put('question',digits.D['question'],38,40,63)
put('questiondown',digits.rot180(digits.D['question'],490,420),40,38,0xBF)
for n,u,l in (('plus',43,None),('equal',61,None),('less',60,None),('greater',62,None),('multiply',0xD7,38),('slash',47,20),('bar',124,48),('percent',37,36),('bracketleft',91,40),('bracketright',93,24)):
    b=box(digits.D[n]); w=round(b[2]-b[0]); l=round((FIG-w)/2) if l is None else l
    put(n,digits.D[n],l,FIG-w-l if n in('plus','equal','less','greater') else {'bracketleft':24,'bracketright':40}.get(n,l),u)
glyphs['space']={'c':[],'refs':[],'adv':240,'uni':32}; glyphs['uni00A0']={'c':[],'refs':[],'adv':240,'uni':0xA0}
nd=rect(40,0,420,700)+rev(rect(110,70,280,560)); glyphs['.notdef']={'c':nd,'refs':[],'adv':500,'uni':None}
# ---------- resolve contours for measuring ----------
def full(n):
    g=glyphs[n]; cs=list(g['c'])
    for r,dx,dy in g['refs']: cs+=cu(full(r),dx,dy)
    return cs
PR={n:profile(full(n)) for n in glyphs if n not in('space','uni00A0','.notdef')}
# ---------- kerning ----------
CAP=lambda n:glyphs[n].get('base',n)
UC=[n for n in glyphs if CAP(n) in SB and CAP(n)[0].isupper()]
LC=[n for n in glyphs if CAP(n) in SB and CAP(n) not in UC and not CAP(n) in('exclam','period','comma','parenleft','parenright','braceleft','braceright')]
PU=['period','comma','colon','semicolon','ellipsis','hyphen','uni00AD','endash','emdash','quotesingle','quotedbl','quoteright','quotedblright','quoteleft','quotedblleft','quotesinglbase','quotedblbase','exclam','question','parenleft','parenright','braceleft','braceright','periodcentered']
def ext(n):
    L,_=PR[n]; m=L<INF; return YS[m].min(),YS[m].max()
CAPD=210
def gaps(a,b):
    RL=glyphs[a]['adv']-PR[a][1]; LR=PR[b][0]; return np.where((RL>1e5)|(LR>1e5),1e5,RL+LR)
def metric(g,m,k): return np.minimum(g[m]+k,CAPD+0).mean()
def zn(a,b):
    def z(n):
        if n in PU and n not in('exclam','question','parenleft','parenright','braceleft','braceright'): e=ext(n); return e[0]-45,e[1]+45
        if CAP(n) in UC or n in('exclam','question','parenleft','parenright','braceleft','braceright'): return 0,700
        return 0,420
    (a0,a1),(b0,b1)=z(a),z(b); return max(a0,b0),min(a1,b1)
def closest(a,b,k,D):
    """extra shift needed so that outlines keep distance D"""
    RL=glyphs[a]['adv']-PR[a][1]+k; LR=PR[b][0]; need=-1e9
    for s in range(-int(D//STEP),int(D//STEP)+1):
        dy=abs(s*STEP); 
        if dy>=D: continue
        A=RL[max(0,-s):len(RL)-max(0,s)]; B=LR[max(0,s):len(LR)-max(0,-s)]
        ok=(A<1e5)&(B<1e5)
        if ok.any(): need=max(need,(math.sqrt(D*D-dy*dy)-(A[ok]+B[ok])).max())
    return need
def refm(A,B):
    v=[]
    for a in A:
        for b in B:
            z=zn(a,b); m=(YS>z[0])&(YS<z[1])
            if m.sum()>4: v.append(metric(gaps(a,b),m,0))
    return float(np.median(v))
REF={('U','U'):refm('HINOEDBR','HINOEDB'),('U','L'):refm('HNOEDB','noeiaudm'),('L','L'):refm('noeiaudmc','noeiaudmc'),('L','U'):refm('noeiaudm','HNOEDB')}
def cls(n): return 'U' if n in UC else 'L' if n in LC else 'P'
def solve(a,b,ref,alpha,floor,lo,hi):
    ba,bb=CAP(a),CAP(b)
    z=zn(ba,bb); m=(YS>z[0])&(YS<z[1]); g=gaps(ba,bb)
    k=0.0
    if m.any():
        l,h=-260.0,120.0
        for _ in range(30):
            c=(l+h)/2
            if metric(g,m,c)>ref: h=c
            else: l=c
        k=alpha*(l+h)/2
    k=max(lo,min(hi,k))
    if abs(k)<10: k=0
    if k<0:
        n=closest(ba,bb,k,floor)
        if n>0: k=min(0,k+n)
    return k
K={}
names=UC+LC+PU
for a in names:
    for b in names:
        ca,cb=cls(a),cls(b); k=0
        if ca+cb in('UU','UL','LL','LU'):
            if ca+cb!='LU': k=solve(a,b,REF[(ca,cb)],{'UU':0.62,'UL':0.62,'LL':0.55}[ca+cb],{'UU':54,'UL':50,'LL':44}[ca+cb],-130,0)
        elif (ca=='P')!=(cb=='P'):
            o,p=(b,a) if ca=='P' else (a,b)
            if p in('parenleft','parenright','braceleft','braceright','exclam','question'): k=0
            else:
                R=refm(['H','n','o','O'],[p]) if ca!='P' else refm([p],['H','n','o','O'])
                k=solve(a,b,R,0.7,48,-130,0)
        n=closest(a,b,k,56 if a in('dcaron','tcaron','lcaron','Lcaron') else 36 if cls(a)=='L' and cls(b)=='L' else 40)
        if n>2: k+=n
        k=int(round(k/5.0)*5)
        if abs(k)<10: k=0
        if k: K[(a,b)]=k
# group identical rows / columns
rows={a:tuple(K.get((a,b),0) for b in names) for a in names}
cols={b:tuple(K.get((a,b),0) for a in names) for b in names}
def group(d):
    o={}
    for n,v in d.items():
        if any(v): o.setdefault(v,[]).append(n)
    return list(o.values())
R_,C_=group(rows),group(cols)
mat=[0]*(len(C_)+1)
for r in R_: mat+=[0]+[K.get((r[0],c[0]),0) for c in C_]
json.dump({'glyphs':glyphs,'kern':{'first':R_,'second':C_,'mat':mat}},open('out/font.json','w'))
if __name__=='__main__':
    print(len(glyphs),'glyphs;',len(K),'pairs;',len(R_),'x',len(C_),'classes'); print({k:round(v) for k,v in REF.items()})
    for p in 'AV VA AT TA LT LY To Te Ta Ty Yo Vo Wo PA FA Av Ay Ko RT OV AO ry rv ro ra ko ka fi fl ff fb fo tt ty vo yo xo ov oe nn at'.split(): print(p,K.get(tuple(p),0),end='  ')
    print(); 
    for p in [('T','period'),('V','comma'),('P','period'),('F','comma'),('r','comma'),('y','period'),('T','hyphen'),('L','quoteright'),('A','quotedblright'),('T','ecaron'),('T','odieresis'),('dcaron','a'),('dcaron','l'),('tcaron','e'),('lcaron','k'),('f','icaron'),('f','iacute'),('V','aacute'),('g','j'),('j','j'),('Y','aring'),('quotedblbase','T'),('quotedblbase','V')]: print(p,K.get(p,0),end=' ')
    print(); print('positive:',{ ''.join(k) if all(len(q)==1 for q in k) else k:v for k,v in K.items() if v>0 and all(len(q)==1 for q in k)})
