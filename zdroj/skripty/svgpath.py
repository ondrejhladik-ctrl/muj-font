# minimal SVG path -> absolute segments (M/L/C/Z)
import re, math
TOK=re.compile(r'[MmLlHhVvCcSsQqZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?')
def parse(d):
    t=TOK.findall(d); i=0; x=y=sx=sy=0.0; cmd=None; out=[]; cur=None; last=None
    def n():
        nonlocal i
        v=float(t[i]); i+=1; return v
    while i<len(t):
        if t[i].isalpha(): cmd=t[i]; i+=1
        r=cmd.islower(); c=cmd.upper()
        if c=='Z':
            if cur: out.append(cur)
            cur=None; x,y=sx,sy; last=None; continue
        if c=='M':
            a,b=n(),n()
            if r: a+=x; b+=y
            if cur: out.append(cur)
            x,y=a,b; sx,sy=x,y; cur=[('M',(x,y))]; cmd='l' if r else 'L'; last=None; continue
        if cur is None: cur=[('M',(x,y))]
        if c in 'LHV':
            if c=='L':
                a,b=n(),n()
                if r:a+=x;b+=y
            elif c=='H':
                a=n(); b=y
                if r:a+=x
            else:
                b=n(); a=x
                if r:b+=y
            cur.append(('L',(a,b))); x,y=a,b; last=None
        elif c in 'CS':
            if c=='C':
                p1=(n(),n()); 
                if r:p1=(p1[0]+x,p1[1]+y)
            else:
                p1=(2*x-last[0],2*y-last[1]) if last and last[2]=='C' else (x,y)
            p2=(n(),n()); p3=(n(),n())
            if r: p2=(p2[0]+x,p2[1]+y); p3=(p3[0]+x,p3[1]+y)
            cur.append(('C',p1,p2,p3)); last=(p2[0],p2[1],'C'); x,y=p3
        elif c=='Q':
            q=(n(),n()); p=(n(),n())
            if r: q=(q[0]+x,q[1]+y); p=(p[0]+x,p[1]+y)
            cur.append(('C',(x+2/3*(q[0]-x),y+2/3*(q[1]-y)),(p[0]+2/3*(q[0]-p[0]),p[1]+2/3*(q[1]-p[1])),p)); x,y=p; last=None
        else: raise ValueError(cmd)
    if cur: out.append(cur)
    return out
K=0.5522847498
def circle(cx,cy,r):
    k=K*r
    return [[('M',(cx+r,cy)),('C',(cx+r,cy+k),(cx+k,cy+r),(cx,cy+r)),('C',(cx-k,cy+r),(cx-r,cy+k),(cx-r,cy)),('C',(cx-r,cy-k),(cx-k,cy-r),(cx,cy-r)),('C',(cx+k,cy-r),(cx+r,cy-k),(cx+r,cy))]]
def rect(x,y,w,h): return [[('M',(x,y)),('L',(x+w,y)),('L',(x+w,y+h)),('L',(x,y+h))]]
def load(fn):
    s=open(fn,encoding='utf8').read(); shapes=[]
    for m in re.finditer(r'<(path|circle|rect)\b([^>]*)>',s):
        A=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(2)))
        k=m.group(1)
        if k=='path': c=parse(A['d'])
        elif k=='circle': c=circle(*(float(A[q]) for q in('cx','cy','r')))
        else: c=rect(*(float(A[q]) for q in('x','y','width','height')))
        shapes.append((k,c))
    return shapes
def flat(c,N=16):
    pts=[]; p=None
    for s in c:
        if s[0]=='C':
            a,b,d=s[1:]
            for j in range(1,N+1):
                u=j/N;v=1-u
                pts.append(tuple(v**3*p[q]+3*v*v*u*a[q]+3*v*u*u*b[q]+u**3*d[q] for q in(0,1)))
            p=d
        else: pts.append(s[1]); p=s[1]
    return pts
def bbox(shape):
    P=[q for c in shape for q in flat(c)]
    X=[q[0] for q in P];Y=[q[1] for q in P]
    return min(X),min(Y),max(X),max(Y)
