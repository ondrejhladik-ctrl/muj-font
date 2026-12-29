import json,sys,math; sys.path.insert(0,'.')
import numpy as np
from geom import flatn
G=json.load(open('out/clean.json'))
STEP=5; YS=np.arange(-300,1000,STEP)+2.5
INF=1e6
def profile(cs):
    L=np.full(len(YS),INF);R=np.full(len(YS),-INF)
    for c in cs:
        P=flatn(c)
        for (x0,y0),(x1,y1) in zip(P,P[1:]+P[:1]):
            if y0==y1: continue
            lo,hi=min(y0,y1),max(y0,y1)
            m=(YS>=lo)&(YS<hi)
            if m.any():
                x=x0+(YS[m]-y0)*(x1-x0)/(y1-y0); L[m]=np.minimum(L[m],x); R[m]=np.maximum(R[m],x)
    return L,R
def zone(g):
    cs=G[g]; return (0,700) if g[0].isupper() or g in('parenleft','parenright','braceleft','braceright','exclam') else (0,420)
def lsb_rsb(g,area,depth,z=None):
    L,R=profile(G[g]); a,b=z or zone(g); m=(YS>a)&(YS<b)
    xl,xr=L[m].min(),R[m].max()
    wl=np.minimum(L[m]-xl,depth).mean(); wr=np.minimum(xr-R[m],depth).mean()
    X=[n['p'][0] for c in G[g] for n in c]
    return area-wl-(xl-min(X)), area-wr-(max(X)-xr)
if __name__=='__main__':
    LCA,LCD=74,90; UCA,UCD=86,120
    for g in G:
        if g in('acute','ring','caron'): continue
        up=zone(g)[1]==700
        l,r=lsb_rsb(g,UCA if up else LCA,UCD if up else LCD)
        print('%-10s %4d %4d'%(g,l,r),end='   ')
        if list(G).index(g)%5==4: print()
