# Draws the profile README's SVGs. Text becomes outlines, so no font has to load on GitHub.
# Usage: python build.py <fonts dir> <output dir>   (pip install fonttools brotli uharfbuzz)
# Fonts: Archivo (text and condensed cuts) and JetBrains Mono, both OFL.
import math, io, sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.basePen import BasePen
F=sys.argv[1]+'/'; OUT=sys.argv[2]
G,S1,LINE,T1,T2,T4,ACC='#1a1e1c','#20251f','#3a423d','#e6e8e3','#c9cdc5','#959b95','#a9c6ad'

class Face:
    def __init__(s,file,**loc):
        f=TTFont(F+file); f.flavor=None
        if loc: f=instantiateVariableFont(f,loc)
        b=io.BytesIO(); f.save(b); f=TTFont(io.BytesIO(b.getvalue()))
        s.gs=f.getGlyphSet(); s.order=f.getGlyphOrder(); s.f=hb.Font(hb.Face(b.getvalue()))
    def shape(s,t):
        b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(s.f,b,{'liga':False}); return b
    def width(s,t,size,track=0): return sum(p.x_advance+track*1000 for p in s.shape(t).glyph_positions)*size/1000
    def path(s,t,x,y,size,m=lambda x,y:(x,y),track=0):
        b=s.shape(t); out=[]; cx=0; k=size/1000
        for i,p in zip(b.glyph_infos,b.glyph_positions):
            ox=cx+p.x_offset
            pen=P(s.gs,lambda px,py,ox=ox:m(x+(ox+px)*k,y-(py+p.y_offset)*k)); s.gs[s.order[i.codepoint]].draw(pen); out+=pen.o
            cx+=p.x_advance+track*1000
        return ''.join(out)
def n(v):
    r=f'{v:.1f}'; r=r[:-2] if r.endswith('.0') else r
    return '0' if r=='-0' else r
class P(BasePen):
    def __init__(s,gs,m): super().__init__(gs); s.m=m; s.o=[]; s.p=(0,0)
    def c(s,*pts):
        q=[tuple(round(v*10) for v in s.m(*p)) for p in pts]; t=''
        for a in q:
            for v,w in zip(a,s.p):
                z=n((v-w)/10).replace('0.','.',1) if abs(v-w)<10 else n((v-w)/10)
                t+=z if (not t or z[0]=='-') else ' '+z
        s.p=q[-1]; return t
    def _moveTo(s,p): s.p=(0,0); s.o.append('M'+s.c(p)); s.st=s.p
    def _lineTo(s,p): s.o.append('l'+s.c(p))
    def _curveToOne(s,a,b,c): s.o.append('c'+s.c(a,b,c))
    def _qCurveToOne(s,a,b): s.o.append('q'+s.c(a,b))
    def _closePath(s): s.o.append('z'); s.p=s.st

head=Face('archivo-text.woff2',wght=700); body=Face('archivo-text.woff2',wght=450); bold=Face('archivo-text.woff2',wght=650)
voice=Face('archivo-voice.woff2',wght=700,wdth=75); mono=Face('jetbrains-mono.woff2')

# (kind, name lines, query that retrieves it)
R={
'grapevine':('role 2023-now',['Grapevine Tech'],0),'ai':('skills',['AI & LLM','engineering'],0),'ops':('skills',['LLM deployment','& evals'],0),
'finaps':('AI product',['Finaps'],1),'createcv':('AI product',['CreateCV'],1),'scrummy':('AI product',['Scrummy'],1),'tryveo':('AI product',['TryVeo'],1),'strongy':('AI product',['Strongy'],1),
'udemy':('highlight',['100K+ developers','taught'],2),'mern':('course',['MERN Stack -','Complete Blog'],2),'figma':('course',['Mastering UI/UX','using Figma'],2),'html':('course',['Mastering HTML'],2),'deno':('course',['Mastering Deno'],2),
'years':('highlight',['12 years building','software'],None),'aws':('highlight',['AWS Certified','Cloud Practitioner'],None),'edu':('highlight',['BSc CS, MBA'],None),
'web':('skills',['Web & mobile'],None),'apis':('skills',['APIs & data'],None),'cloud':('skills',['Cloud & DevOps'],None),'product':('skills',['Product & UI'],None),
'pasha':('role 2021-2023',['Pasha Bank'],None),'travolic':('role 2019-2021',['Travolic'],None),'azer':('role 2017-2019',['Azerconnect'],None),'cstreet':('role 2015-2017',['CStreet Media'],None),
'crbn':('role 2014-2015',['CRBN Tech'],None),'jagaad':('role 2022-2024',['Jagaad Academy'],None),'ask':('retrieval demo',['Ask the index'],None),'yt':('teaching',['Ilkin Dev','on YouTube'],None),
}
Q=['who ships LLMs to production?','what has Ilkin built?','who taught 100K+ developers?']
CNT=['3 matches','5 matches','5 matches']
T=18.0; SLOT=6.0; START=2.4
pc=lambda s:f'{s/T*100:.2f}%'

def scene(grid,cam):
    rz,rx=math.radians(cam['rz']),math.radians(cam['rx']); d=cam['d']
    def proj(x,y,z=0):
        X=x*math.cos(rz)-y*math.sin(rz); Y=x*math.sin(rz)+y*math.cos(rz)
        Yy=Y*math.cos(rx)-z*math.sin(rx); Z=Y*math.sin(rx)+z*math.cos(rx)
        k=d/(d-Z); return cam['cx']+X*k*cam['s'],cam['cy']+Yy*k*cam['s']
    out=[]
    for r,row in enumerate(grid):
        for c,key in enumerate(row):
            if not key: continue
            kind,name,q=R[key]; x0=(c-cam['ox'])*212; y0=(r-cam['oy'])*92; W,H,rad=200,80,10
            m=lambda x,y:proj(x0+x,y0+y)
            pr=lambda *a:' '.join(n(v) for p in a for v in m(*p))
            card=f'M{pr((rad,0))}L{pr((W-rad,0))}Q{pr((W,0),(W,rad))}L{pr((W,H-rad))}Q{pr((W,H),(W-rad,H))}L{pr((rad,H))}Q{pr((0,H),(0,H-rad))}L{pr((0,rad))}Q{pr((0,0),(rad,0))}Z'
            a=proj(x0+W/2,y0+H/2); b=proj(x0+W/2,y0+H/2,34); dx,dy=b[0]-a[0],b[1]-a[1]
            kp=mono.path(kind,14,21,12,m); np=''.join(voice.path(t,14,43+i*21,21,m) for i,t in enumerate(name))
            cls='c' if q is None else f'c q{q}'
            i=0 if q is None else sum(1 for k in list(R)[:list(R).index(key)] if R[k][2]==q)
            st='' if q is None else f' style="--x:{n(dx)}px;--y:{n(dy)}px;--d:{i*.09:.2f}s"'
            sh='' if q is None else f'<path class="s" d="{card}"/>'
            out.append((a[1],f'<g class="{cls}"{st}>{sh}<g class="l"><path class="f" d="{card}"/><path class="k" d="{kp}"/><path class="n" d="{np}"/></g></g>'))
    return '\n'.join(s for _,s in sorted(out,key=lambda t:t[0]))

def css(bar):
    cw=mono.width('0',bar['fs']); o=[]
    dl=[f'{k*SLOT-START-(T if k else 0):.2f}s' for k in range(3)]
    o.append(f'''.f{{fill:{S1};stroke:{LINE};stroke-width:1}}.k{{fill:{T4}}}.n{{fill:{T2}}}.s{{fill:#0c0f0d;opacity:0}}
.q0 .l{{transform:translate(var(--x),var(--y))}}.q0 .f{{fill:{T1};stroke:{T1}}}.q0 .k{{fill:#4a514c}}.q0 .n{{fill:{G}}}.q0 .s{{opacity:.55}}
.t1,.t2{{opacity:0}}
@keyframes l{{0%,{pc(1.4)}{{transform:none;animation-timing-function:cubic-bezier(.16,1,.3,1)}}{pc(2.2)},{pc(5.2)}{{transform:translate(var(--x),var(--y));animation-timing-function:cubic-bezier(.6,0,.4,1)}}{pc(5.7)},100%{{transform:none}}}}''')
    for nm,prop,a,b in [('f','fill',S1,T1),('k','fill',T4,'#4a514c'),('n','fill',T2,G),('s','opacity','0','.55')]:
        x=lambda v:f'{prop}:{v}'+(f';stroke:{LINE if v==a else T1}' if nm=='f' else '')
        o.append(f'@keyframes {nm}{{0%,{pc(1.4)}{{{x(a)}}}{pc(1.75)},{pc(5.2)}{{{x(b)}}}{pc(5.6)},100%{{{x(a)}}}}}')
    o.append(f'@keyframes t{{0%,{pc(5.8)}{{opacity:1}}{pc(5.81)},99.99%{{opacity:0}}100%{{opacity:1}}}}')
    o.append(f'@keyframes m{{0%,{pc(1.4)}{{opacity:0}}{pc(1.7)},{pc(5.8)}{{opacity:1}}{pc(5.81)},100%{{opacity:0}}}}@keyframes b{{0%,55%{{opacity:1}}56%,100%{{opacity:0}}}}')
    for k,q in enumerate(Q):
        w=cw*len(q)
        o.append(f'.v{k}{{transform:translateX({n(w)}px)}}@keyframes v{k}{{0%{{transform:none;animation-timing-function:steps({len(q)},end)}}{pc(1.25)},100%{{transform:translateX({n(w)}px)}}}}')
    o.append('@media (prefers-reduced-motion:no-preference){')
    for c in 'lfkns': o.append(f'.q0 .{c},.q1 .{c},.q2 .{c}{{animation:{c} {T:g}s infinite}}')
    for k in range(3):
        o.append(f'.q{k} *{{animation-delay:calc({dl[k]} + var(--d))!important}}.t{k}{{animation:t {T:g}s infinite {dl[k]}}}.t{k} .m{{animation:m {T:g}s infinite {dl[k]}}}.v{k}{{animation:v{k} {T:g}s infinite {dl[k]}}}')
    o.append('.r{animation:b 1.1s infinite}}')
    return ''.join(o)

def bar(b):
    x,y,w,h,fs=b['x'],b['y'],b['w'],b['h'],b['fs']; by=y+h/2+fs*.35; tx=x+38
    o=[f'<clipPath id="b"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9"/></clipPath><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="#141816" stroke="#707370"/>',
       f'<g fill="none" stroke="{ACC}" stroke-width="2" stroke-linecap="round"><circle cx="{x+18}" cy="{y+h/2-1}" r="5"/><path d="M{x+22} {y+h/2+3}l4 4"/></g><g clip-path="url(#b)">']
    for k,q in enumerate(Q):
        # typing: an opaque cover slides off the text one character at a time
        o.append(f'<g class="t{k}"><path fill="{T1}" d="{mono.path(q,tx,by,fs)}"/><g class="v{k}"><rect x="{tx}" y="{y+1}" width="{w}" height="{h-2}" fill="#141816"/><rect class="r" x="{tx+2}" y="{y+h/2-fs*.62:.1f}" width="2" height="{fs*1.24:.1f}" fill="{ACC}"/></g>')
        cwid=mono.width(CNT[k],b['cs']); cxp,cy=b['count'](cwid)
        o.append('</g>'); 
        o.append(f'<!--c{k}-->')
    o.append('</g>')
    for k in range(3):
        cwid=mono.width(CNT[k],b['cs']); cxp,cy=b['count'](cwid)
        o.append(f'<g class="t{k}"><path class="m" fill="{ACC}" d="{mono.path(CNT[k],cxp,cy,b["cs"])}"/></g>')
    return ''.join(o)

ALT='Ilkin Guluzada, Forward-Deployed Engineer in Baku. I embed with your team and ship LLMs to production.'
def hero(file,W,H,texts,barcfg,grid,cam,fades):
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img"><title>{ALT}</title><style>{css(barcfg)}</style>',
       f'<clipPath id="p"><rect width="{W}" height="{H}" rx="16"/></clipPath><defs>{"".join(f[0] for f in fades)}</defs><g clip-path="url(#p)"><rect width="{W}" height="{H}" fill="{G}"/>',
       scene(grid,cam),*[f[1] for f in fades]]
    for face,t,x,y,size,col,tr in texts: s.append(f'<path fill="{col}" d="{face.path(t,x,y,size,track=tr)}"/>')
    s+= [bar(barcfg),f'</g><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="15.5" fill="none" stroke="{LINE}"/></svg>']
    open(f'{OUT}/{file}','w').write('\n'.join(s))
def fade(i,x1,y1,x2,y2,x,y,w,h,a=1):
    return (f'<linearGradient id="g{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{G}" stop-opacity="{a}"/><stop offset="1" stop-color="{G}" stop-opacity="0"/></linearGradient>',f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#g{i})"/>')

wide=[['jagaad','html','deno','edu'],['udemy','mern','figma','aws'],['years','tryveo','strongy','ask'],['finaps','createcv','scrummy','yt'],['grapevine','ai','ops','web'],['cloud','apis','product','pasha'],['travolic','azer','cstreet','crbn']]
hero('hero.svg',880,470,
 [(voice,'Ilkin Guluzada',40,62,27,T1,0)]+[(head,t,40,125+i*48,46,T1,-.025) for i,t in enumerate(['I embed with','your team and','ship LLMs to','production.'])]
 +[(body,t,40,310+i*23,16,T2,0) for i,t in enumerate(['Forward-Deployed Engineer in Baku.','LLM agents, RAG and evals, built on','twelve years of full-stack engineering.'])],
 dict(x=40,y=384,w=304,h=42,fs=14,cs=12,count=lambda w:(41,454)),
 wide,dict(rz=-12,rx=38,d=1500,s=.735,cx=682,cy=238,ox=2,oy=3.5),
 [fade(1,0,0,0,1,330,0,550,34),fade(2,0,1,0,0,330,390,550,80)])
nar=[['jagaad','edu','ask'],['udemy','mern','aws'],['deno','html','figma'],['tryveo','strongy','years'],['finaps','createcv','scrummy'],['grapevine','ai','ops'],['cloud','apis','web'],['pasha','travolic','azer']]
hero('hero-narrow.svg',400,652,
 [(voice,'Ilkin Guluzada',24,48,24,T1,0)]+[(head,t,24,102+i*41,39,T1,-.025) for i,t in enumerate(['I embed with your','team and ship LLMs','to production.'])]
 +[(body,t,24,222+i*23,16.5,T2,0) for i,t in enumerate(['Forward-Deployed Engineer in Baku.','LLM agents, RAG and evals, built on','twelve years of full-stack engineering.'])],
 dict(x=24,y=288,w=352,h=44,fs=14.5,cs=12.5,count=lambda w:(25,354)),
 nar,dict(rz=-9,rx=36,d=1500,s=.585,cx=200,cy=514,ox=1.48,oy=3.75),
 [fade(1,0,0,0,1,0,363,400,34),fade(2,0,1,0,0,0,630,400,22),('',f'<rect width="400" height="364" fill="{G}"/>')])

ROLES=[('Grapevine Tech','Senior Software Engineer',2023,2027,'2023 to now'),('Jagaad Academy','Frontend Coach',2022,2024,'2022 to 2024'),('Pasha Bank','Lead of Front-end Engineering',2021,2023,'2021 to 2023'),('Travolic','Lead Full-Stack Engineer',2019,2021,'2019 to 2021'),('Azerconnect','Senior Software Engineer',2017,2019,'2017 to 2019'),('CStreet Media','Lead Software Engineer',2015,2017,'2015 to 2017'),('CRBN Tech','Software Engineer',2014,2015,'2014 to 2015')]
def timeline(file,W,narrow):
    pad=24 if narrow else 40; rowh=56 if narrow else 42; top=52; H=top+rowh*7+(14 if narrow else 22); X=lambda y:pad+(y-2014)/13*(W-2*pad)
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img"><title>Experience, 2014 to now</title><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="15.5" fill="{G}" stroke="{LINE}"/>']
    for y in range(2014,2027,4 if narrow else 2):
        s.append(f'<path stroke="#2b322e" d="M{X(y):.1f} {top-10}V{H-16}"/><path fill="{T4}" d="{mono.path(str(y),X(y),30,12)}"/>')
    for i,(co,ti,a,b,yr) in enumerate(ROLES):
        y=top+i*rowh; x0,x1=X(a),X(b)-4; lit=i==0; bh=12 if narrow else 26; by=y+(30 if narrow else 4)
        s.append(f'<rect x="{x0:.1f}" y="{by}" width="{x1-x0:.1f}" height="{bh}" rx="{4 if narrow else 6}" fill="{T1 if lit else "#2b322e"}" stroke="{T1 if lit else "#4a534d"}"/>')
        fc,ft=(16.5,13.5) if narrow else (17.5,14.5); wc=voice.width(co,fc); wt=body.width(ti,ft); tot=wc+10+wt; ty=y+(21 if narrow else 22)
        if narrow: lx=min(x0,W-pad-tot)
        else: lx=x1+12 if x1+12+tot<W-pad else x0-12-tot
        # keep year lines from running through the words
        s.append(f'<rect x="{lx-4:.1f}" y="{ty-16}" width="{tot+8:.1f}" height="22" fill="{G}"/><path fill="{T1}" d="{voice.path(co,lx,ty,fc)}"/><path fill="{"#b7bcb4"}" d="{body.path(ti,lx+wc+10,ty,ft)}"/>')
    s.append('</svg>'); open(f'{OUT}/{file}','w').write('\n'.join(s))
timeline('experience.svg',880,False); timeline('experience-narrow.svg',400,True)
