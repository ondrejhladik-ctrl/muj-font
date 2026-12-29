# run with FontForge's ffpython: build.py <font.json> <outdir> <Family Name>
import fontforge,json,sys,os,psMat
J=json.load(open(sys.argv[1])); OUT=sys.argv[2]; FAM=sys.argv[3]; PS=FAM.replace(' ',''); VER='1.200'
def make():
    f=fontforge.font(); f.encoding='UnicodeFull'; f.em=1000; f.ascent=800; f.descent=200
    f.copyright='Copyright (c) 2026'
    f.fontname=PS+'-Regular'; f.familyname=FAM; f.fullname=FAM; f.weight='Regular'; f.version=VER
    f.sfntRevision=1.2
    f.upos=-140; f.uwidth=70
    for tag,v in (('UniqueID','%s;%s-Regular'%(VER,PS)),('Version','Version '+VER),('SubFamily','Regular'),('Family',FAM),('Fullname',FAM)):
        f.appendSFNTName('English (US)',tag,v)
    G=J['glyphs']
    def draw(g,cs):
        pen=g.glyphPen(replace=True)
        for c in cs:
            pen.moveTo(tuple(c[0]['p'])); n=len(c)
            for j in range(n):
                a,b=c[j],c[(j+1)%n]
                if a['o']: pen.curveTo(tuple(a['o']),tuple(b['i'] or b['p']),tuple(b['p']))
                elif j<n-1: pen.lineTo(tuple(b['p']))
            pen.closePath()
        pen=None
    order=['.notdef']+[n for n in G if n!='.notdef']
    for n in order:
        d=G[n]
        g=f.createChar(d['uni'],n) if d['uni'] else f.createChar(-1,n)
        g.glyphname=n
        if d['c']:
            draw(g,d['c'])
            g.correctDirection(); g.removeOverlap(); g.correctDirection(); g.addExtrema('only_good_rm'); g.round(); g.canonicalStart(); g.canonicalContours()
        g.width=d['adv']
    for n in order:
        for r,dx,dy in G[n]['refs']: f[n].addReference(r,psMat.translate(dx,dy))
        f[n].width=G[n]['adv']
    # kerning
    k=J['kern']
    F=[tuple(x) for x in k['first']]; S=[None]+[tuple(x) for x in k['second']]
    w=len(S); mat=k['mat']; 
    f.addLookup('kern','gpos_pair',(),(('kern',(('latn',('dflt','CSY ','SKY ')),('DFLT',('dflt',)))),))
    f.addKerningClass('kern','kern-1',[None]+F if len(mat)==w*(len(F)+1) else F,S,tuple(mat))
    # vertical metrics: identical in all three tables, so line height is the same everywhere
    f.os2_typoascent_add=f.os2_typodescent_add=f.os2_winascent_add=f.os2_windescent_add=f.hhea_ascent_add=f.hhea_descent_add=False
    A,D=1000,300
    f.os2_typoascent=A; f.os2_typodescent=-D; f.os2_typolinegap=0; f.os2_winascent=A; f.os2_windescent=D
    f.hhea_ascent=A; f.hhea_descent=-D; f.hhea_linegap=0; f.os2_use_typo_metrics=True
    f.os2_xheight=420; f.os2_capheight=700; f.os2_weight=400; f.os2_width=5; f.os2_vendor='    '; f.os2_fstype=0; f.os2_stylemap=0x40
    f.os2_panose=(2,6,8,0,0,0,0,0,0,0)
    f.os2_codepages=(0x3,0)
    f.gasp=((65535,('gridfit','antialias','symmetric-smoothing','gridfit+smoothing')),); f.gasp_version=1
    return f
if not os.path.isdir(OUT): os.makedirs(OUT)
f=make(); f.save(os.path.join(OUT,PS+'-Regular.sfd'))
f.private['BlueValues']=(-9,0,420,424,700,709); f.private['OtherBlues']=(-280,-280); f.private['StdHW']=(70,); f.private['StdVW']=(140,); f.private['StemSnapH']=(70,); f.private['StemSnapV']=(70,140)
for g in f.glyphs():
    g.autoHint()
f.generate(os.path.join(OUT,PS+'-Regular.otf'),flags=('opentype','no-FFTM-table'))
f.close()
f=make()
for g in f.glyphs():
    pass
f.layers['Fore'].is_quadratic=True
for g in f.glyphs():
    if g.foreground and len(g.foreground): g.round()
    g.autoHint(); 
f.selection.all(); f.autoInstr()
f.generate(os.path.join(OUT,PS+'-Regular.ttf'),flags=('opentype','no-FFTM-table'))
try: f.generate(os.path.join(OUT,PS+'-Regular.woff2'),flags=('opentype','no-FFTM-table'))
except Exception as e: print('woff2',e)
bad=[(g.glyphname,hex(g.validate(True))) for g in f.glyphs() if g.validate(True) not in(0,1)]
print('validate',bad)
