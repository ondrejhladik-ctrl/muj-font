def flatn(c,N=24):
    P=[];n=len(c)
    for j in range(n):
        a,b=c[j],c[(j+1)%n]; p0,p3=a['p'],b['p']; P.append(tuple(p0))
        if a['o']:
            p1,p2=a['o'],b['i'] or b['p']
            for k in range(1,N):
                u=k/N;v=1-u; P.append(tuple(v**3*p0[q]+3*v*v*u*p1[q]+3*v*u*u*p2[q]+u**3*p3[q] for q in(0,1)))
    return P
