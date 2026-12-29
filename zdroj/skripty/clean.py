# SVG shapes -> clean glyph outlines in font units (1000 upm, 1 module = 70)
import sys,json,math; sys.path.insert(0,'.')
from svgpath import *; from glyphmap import MAP
S=load('in/src.svg'); K0=700/34.82
G=35.0
def near(v,t): 
    r=round(v/G)*G
    return r if abs(v-r)<=t else None
def ang(a,b): return math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
def off_axis(a,b):
    # (axis, deviation in degrees)
    d=abs(ang(a,b))%180; h=min(d,180-d); v=abs(d-90)
    return ('H',h) if h<v else ('V',v)
def clean(c):
    """c: list of nodes {p, i(in handle), o(out handle)} closed"""
    P=[];n=len(c)
    segs=[]
    prev=c[0][-1]
    for s in c[1:]: segs.append([prev,None,None,s[1]] if s[0]=='L' else [prev,s[1],s[2],s[3]]); prev=s[-1]
    if math.dist(prev,c[0][1])>0: segs.append([prev,None,None,c[0][1]])
    # add missing extrema
    def split(s,t):
        l=lambda a,b:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
        a,b,c_,d=s; ab,bc,cd=l(a,b),l(b,c_),l(c_,d); abc,bcd=l(ab,bc),l(bc,cd); m=l(abc,bcd)
        return [a,ab,abc,m],[m,bcd,cd,d]
    ns=[]
    for s_ in segs:
        st=[s_]
        while st:
            s=st.pop(0); done=True
            if s[1]:
                for ax in(0,1):
                    p=[q[ax] for q in s]; A_=-p[0]+3*p[1]-3*p[2]+p[3]; B_=2*(p[0]-2*p[1]+p[2]); C_=p[1]-p[0]
                    rts=[]
                    if abs(A_)<1e-9: rts=[-C_/B_] if abs(B_)>1e-9 else []
                    else:
                        D_=B_*B_-4*A_*C_
                        if D_>=0: rts=[(-B_+e*math.sqrt(D_))/(2*A_) for e in(1,-1)]
                    for t in rts:
                        if 0.03<t<0.97:
                            v=(1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]
                            if v>max(p[0],p[3])+1.5 or v<min(p[0],p[3])-1.5:
                                a,b=split(s,t); st=[a,b]+st; done=False; break
                    if not done: break
            if done: ns.append([s[0],s[1],s[2],s[3]])
    segs=ns
    # straight "curves" -> lines
    for s in segs:
        if s[1]:
            L=math.dist(s[0],s[3])
            if L>1e-6:
                f=lambda q:abs((s[3][0]-s[0][0])*(q[1]-s[0][1])-(s[3][1]-s[0][1])*(q[0]-s[0][0]))/L
                if f(s[1])<0.6 and f(s[2])<0.6: s[1]=s[2]=None
    # drop tiny segments
    ch=True
    while ch:
        ch=False
        for j,s in enumerate(segs):
            if math.dist(s[0],s[3])<8.0 and (s[1] is None or math.dist(s[1],s[2])<9):
                a=segs[j-1]; b=segs[(j+1)%len(segs)]
                m=((s[0][0]+s[3][0])/2,(s[0][1]+s[3][1])/2)
                # keep the corner that a long line defines
                da=(m[0]-a[3][0],m[1]-a[3][1]); db=(m[0]-b[0][0],m[1]-b[0][1])
                if a[2]: a[2]=(a[2][0]+da[0],a[2][1]+da[1])
                if b[1]: b[1]=(b[1][0]+db[0],b[1][1]+db[1])
                a[3]=m;b[0]=m; segs.pop(j); ch=True; break
    # merge collinear lines
    ch=True
    while ch:
        ch=False
        for j in range(len(segs)):
            a=segs[j-1];b=segs[j]
            if a[1] is None and b[1] is None:
                L=math.dist(a[0],b[3])
                if L<1.0:      # zero-width spike
                    i1,i2=sorted(((j-1)%len(segs),j),reverse=True); nx=segs[(j+1)%len(segs)]; nx[0]=a[0]; segs.pop(i1); segs.pop(i2); ch=True; break
                d=abs((b[3][0]-a[0][0])*(a[3][1]-a[0][1])-(b[3][1]-a[0][1])*(a[3][0]-a[0][0]))/L
                dot=(a[3][0]-a[0][0])*(b[3][0]-b[0][0])+(a[3][1]-a[0][1])*(b[3][1]-b[0][1])
                if d<1.6 and (dot>0 or 1): a[3]=b[3]; segs.pop(j); ch=True; break
    return [{'p':list(s[0]),'o':list(s[1]) if s[1] else None,'i':list(segs[j-1][2]) if segs[j-1][2] else None} for j,s in enumerate(segs)]
def snap(cs,lo,hi,free):
    """align nodes: lines that are almost H/V become exact and land on the grid"""
    N=[(ci,j) for ci,c in enumerate(cs) for j in range(len(c))]
    par={0:{q:q for q in N},1:{q:q for q in N}}
    def find(ax,q):
        while par[ax][q]!=q: q=par[ax][q]
        return q
    fixed={0:set(),1:set()}
    for ci,c in enumerate(cs):
        n=len(c)
        for j in range(n):
            a,b=c[j],c[(j+1)%n]; A,B=(ci,j),(ci,(j+1)%n)
            if a['o'] is None:
                ax,dev=off_axis(a['p'],b['p']); L=math.dist(a['p'],b['p'])
                w=abs(a['p'][1]-b['p'][1]) if ax=='H' else abs(a['p'][0]-b['p'][0])
                if w<=4 and L>8:
                    k=1 if ax=='H' else 0; par[k][find(k,A)]=find(k,B); fixed[k]|={A,B}
            # extrema: both handles on an axis
            if a['i'] and a['o']:
                x1,d1=off_axis(a['p'],a['i']); x2,d2=off_axis(a['p'],a['o'])
                if x1==x2 and d1<4 and d2<4: fixed[1 if x1=='H' else 0].add(A)
    for ax in(0,1):
        grp={}
        for q in N: grp.setdefault(find(ax,q),[]).append(q)
        for g in grp.values():
            v=sum(cs[c][j]['p'][ax] for c,j in g)/len(g)
            t=None
            if any(q in fixed[ax] for q in g):
                t=near(v,4.2)
                if ax==1 and free and (abs(v-hi)<1.5 or abs(v-lo)<1.5): t=None     # keep overshoot
            t=round(v) if t is None else t
            for c,j in g:
                nd=cs[c][j]; d=t-nd['p'][ax]; nd['p'][ax]=t
                for h in('i','o'):
                    if nd[h]: nd[h][ax]+=d
    for c in cs:
        n=len(c)
        for j,nd in enumerate(c):
            pv,nx=c[j-1],c[(j+1)%n]
            for h,other,nb in(('i','o',nx),('o','i',pv)):
                if not nd[h]: continue
                ax,dev=off_axis(nd['p'],nd[h]); lim=4
                if nd[other] is None:
                    a2,d2=off_axis(nd['p'],nb['p'])
                    if a2==ax and d2<0.5: lim=14
                    elif a2!=ax: lim=1.2
                if dev<lim: nd[h][1 if ax=='H' else 0]=nd['p'][1 if ax=='H' else 0]
            # smooth joins that are a few degrees off
            if nd['i'] and nd['o']:
                a=ang(nd['i'],nd['p']); b=ang(nd['p'],nd['o']); d=(b-a+180)%360-180
                if 0.05<abs(d)<9:
                    ai,ao=off_axis(nd['p'],nd['i']),off_axis(nd['p'],nd['o'])
                    if ai[1]<.01 and ao[1]>.01: t=a
                    elif ao[1]<.01 and ai[1]>.01: t=b
                    else: t=a+d/2
                    r=math.radians(t)
                    li=math.dist(nd['i'],nd['p']); lo_=math.dist(nd['o'],nd['p'])
                    nd['i']=[nd['p'][0]-li*math.cos(r),nd['p'][1]-li*math.sin(r)]
                    nd['o']=[nd['p'][0]+lo_*math.cos(r),nd['p'][1]+lo_*math.sin(r)]
            for h in('i','o'):
                if nd[h]: nd[h]=[round(nd[h][0]),round(nd[h][1])]
    return cs
out={}
for g,(ids,kind) in MAP.items():
    b={i:bbox(S[i][1]) for i in ids}
    X0=min(q[0] for q in b.values()); top=min(q[1] for q in b.values()); bot=max(q[3] for q in b.values()); H=(bot-top)*K0
    kf=1.0
    base={'F':lambda:bot,'f':lambda:bot,'R':lambda:(top+bot)/2+350/K0,'r':lambda:(top+bot)/2+210/K0,'Q':lambda:top+(700+8.7)/K0,
          'd':lambda:top+420/K0,'i':lambda:bot,'j':lambda:top+630/K0,'t':lambda:top+630/K0,'P':lambda:287.60,'A':lambda:bot}[kind]()
    top_t={'F':700,'f':420}.get(kind)
    cs=[]
    for i in ids:
        for c in S[i][1]:
            m=lambda p:(( p[0]-X0)*K0, (base-p[1])*K0*(top_t/H if top_t else 1))
            if g=='f' and i==30:          # f was squeezed to ~92 % horizontally -> put the stem back to 2 modules
                m0=m
                def m(p,m0=m0):
                    x,y=m0(p)
                    if x>71 and not (335<y<435 and x>300): x=70+(x-70)/0.9215
                    return x,y
            cc=[(s[0],)+tuple(m(q) for q in s[1:]) for s in c]
            cs.append(clean(cc))
    ys=[q[1] for i in ids for c in S[i][1] for q in [( 0,(base-p[1])*K0) for p in flat(c)]]
    cs=snap(cs,min(ys),max(ys),kind in 'RrQtA')
    # parts that must fuse: push the abutting edge 14 units into the neighbour
    nc=[len(S[i][1]) for i in ids]
    def edge(part,x_from,x_to):
        st=sum(nc[:part])
        for c in cs[st:st+nc[part]]:
            for nd in c:
                if abs(nd['p'][0]-x_from)<3:
                    for q in('p','i','o'):
                        if nd[q]: nd[q][0]+=x_to-x_from
    if g in('j','dotlessj'):          # slab + body -> one contour
        cs=cs[1:]
        for nd in cs[0]:
            if abs(nd['p'][0]-150)<3 and nd['p'][1]>=350: nd['p'][0]=70
    if g=='f':                         # weld the left foot into the stem corner
        foot,body=cs; n=len(body)
        k=[j for j,nd in enumerate(body) if nd['p']==[70.0,0.0] or (abs(nd['p'][0]-70)<1 and abs(nd['p'][1])<1)][0]
        F=[nd for nd in foot if not(abs(nd['p'][0]-70)<1 and abs(nd['p'][1])<1)]
        st=[j for j,nd in enumerate(F) if abs(nd['p'][0])<1 and abs(nd['p'][1])<1][0]
        F=F[st:]+F[:st]                # starts at 0,0
        up=body[(k+1)%n]['p'][1]>body[k]['p'][1]+10 and abs(body[(k+1)%n]['p'][0]-70)<1
        fwd=F[1]['p'][0]<1             # 0,0 -> 0,70 -> ...
        if not fwd: F=[{'p':q['p'],'i':q['o'],'o':q['i']} for q in [F[0]]+F[:0:-1]]
        if not up: F=[{'p':q['p'],'i':q['o'],'o':q['i']} for q in reversed(F)]
        cs=[body[:k]+F+body[k+1:]]
    if g=='exclam':
        c0=(min(m_['p'][0] for m_ in cs[1])+max(m_['p'][0] for m_ in cs[1]))/2
        for nd in cs[1]:
            for q in('p','i','o'): nd[q][0]=round(nd[q][0]+70-c0)
    if g=='k':
        dx=280-min(nd['p'][0] for nd in cs[1])          # stencil gap = exactly 1 module, same as K
        for nd in cs[1]:
            for q in('p','i','o'):
                if nd[q]: nd[q][0]+=dx
    out[g]=cs
json.dump(out,open('out/clean.json','w'))
exec(open('overlay.py').read())
# report
from collections import Counter
for g,cs in out.items():
    X=[n['p'][0] for c in cs for n in c]; Y=[n['p'][1] for c in cs for n in c]
    print(g,len(cs),'nodes',sum(map(len,cs)),'x %g..%g y %g..%g'%(min(X),max(X),min(Y),max(Y)))
