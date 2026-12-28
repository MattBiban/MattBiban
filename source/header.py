"""biban, strung like a bass: gauges .105 .085 .065 .045, bowls are records."""
import math,sys
W,H=1680,640
K=2.23                         # px per .001in of gauge /10
G=[10.5,8.5,6.5,4.5]; T=[g*K for g in G]; GAP=9.8
BAND=sum(T)+3*GAP
R=158; BASE=H-88; XH=BASE-2*R
GROUND,INK,LIT,LABEL="#ff5a43","#1d0809","#fff3dd","#ffc23d"
BPM=112; BEAT=60/BPM; BARS=4; LOOP=BARS*4*BEAT
def cols(x,mirror=False):
    t=T[::-1] if mirror else T; out=[]; c=x
    for w in t: out.append((c+w/2,w)); c+=w+GAP
    return out
def ringradii():
    out=[]; r=R
    for w in T: out.append((r-w/2,w)); r-=w+GAP
    return out
f=lambda v:f"{v:.1f}".rstrip("0").rstrip(".")
def wobble(x,y0,y1,a): 
    # half-sine-ish: one cubic each way; peak offset = .75*handle
    h=a/.75; L=y1-y0
    return f"M{f(x)} {f(y0)}C{f(x+h)} {f(y0+L*.36)} {f(x+h)} {f(y0+L*.64)} {f(x)} {f(y1)}"
def string(x,w,y0,y1,plucks,amp):
    """plucks: [(time_s, velocity)]"""
    keys=[(0,0.0)]; col=[(0,INK)]
    for n,(t,v) in enumerate(plucks):
        nxt=plucks[n+1][0] if n+1<len(plucks) else LOOP
        life=min(.95,nxt-t-.02)
        if t>keys[-1][0]+.004: keys.append((t,0.0))
        half=.042; k=0
        while True:
            tt=t+.012+k*half
            if tt>t+life-.03: break
            a=amp*v*math.exp(-(k*half)/.26)*(1 if k%2==0 else -1)
            if abs(a)<.5: break
            keys.append((tt,a)); k+=1
        keys.append((min(keys[-1][0]+half,t+life),0.0))
        if t>col[-1][0]+.004: col.append((t,INK))
        col+= [(t+.014,LIT),(t+min(.34,life*.8),INK)]
    if keys[-1][0]<LOOP: keys.append((LOOP,0.0))
    if col[-1][0]<LOOP: col.append((LOOP,INK))
    def an(attr,seq,fmt):
        return (f'<animate attributeName="{attr}" dur="{LOOP:.3f}s" repeatCount="indefinite" '
                f'keyTimes="{";".join(f"{min(t/LOOP,1):.4f}".rstrip("0").rstrip(".") or "0" for t,_ in seq)}" values="{";".join(fmt(v) for _,v in seq)}"/>')
    rest=wobble(x,y0,y1,0)
    if not plucks or STATIC: return f'<path d="{rest}" stroke-width="{f(w)}"/>'
    return f'<path d="{rest}" stroke-width="{f(w)}">{an("d",keys,lambda a:wobble(x,y0,y1,a))}{an("stroke",col,str)}</path>'
STATIC="static" in sys.argv
# --- the bassline: an octave groove over four bars, moving left to right through the necks -------
s16=BEAT/4
def at(bar,step): return (bar*16+step)*s16
# (bar, step, neck, string 0=E..3=G, velocity)
necks=["b1","i","b2","a","n1","n2"]
line=[]
def octaves(bar,neck,steps,lo=0,hi=2):
    for n,(s,v) in enumerate(steps): line.append((bar,s,neck,lo if n%2==0 else hi,v))
octaves(0,"b1",[(0,1),(2,.8),(4,.9),(6,.8)]); octaves(0,"b2",[(8,1),(10,.8),(12,.9),(14,.8)])
octaves(1,"i",[(0,1),(2,.8)],1,3); octaves(1,"a",[(4,1),(6,.8),(8,.9),(10,.8)],1,3); octaves(1,"n1",[(12,1),(14,.8)])
octaves(2,"b1",[(0,1),(2,.8),(4,.9),(6,.8)]); octaves(2,"b2",[(8,1),(10,.8),(11,.7),(12,.8)])
line+=[(2,14,"a",3,.8)]
line+=[(3,0,"n2",0,1),(3,2,"n2",2,.8),(3,4,"n1",1,1),(3,6,"n1",3,.8),(3,8,"a",0,1),(3,10,"b2",1,.9),(3,11,"b2",2,.8),(3,12,"i",3,.9),(3,14,"b1",0,1)]
def plucks(neck,s): return sorted((at(b,st),v) for b,st,n,sn,v in line if n==neck and sn==s)
# --- letters --------------------------------------------------------------------------------------
o=[]; defs=[]
def neck(name,x,y0,y1,mirror=False,amp=11):
    cs=cols(x,mirror); g=[]
    for i,(cx,w) in enumerate(cs):
        s=3-i if mirror else i
        g.append(string(cx,w,y0,y1,plucks(name,s),amp))
    return "".join(g)
def record(cx,cy,cut,dur,idn):
    x0,x1=cut
    defs.append(f'<clipPath id="{idn}"><path d="M0 0H{f(x0)}V{H}H0ZM{f(x1)} 0H{W}V{H}H{f(x1)}Z"/></clipPath>')
    rr=ringradii(); g=[f'<g clip-path="url(#{idn})">']
    for r,w in rr: g.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" stroke-width="{f(w)}"/>')
    g.append(f'<g class="spin" style="transform-origin:{f(cx)}px {f(cy)}px;animation-duration:{dur}s">')
    for k,(r,w) in enumerate(rr):
        C=2*math.pi*r
        for a0 in (18+k*9,198+k*9):
            g.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" stroke-width="{f(w)}" stroke="{SHINE}" stroke-dasharray="{f(C*.055)} {f(C)}" transform="rotate({a0} {f(cx)} {f(cy)})"/>')
    hole=R-BAND
    g.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(hole*.62)}" fill="{LABEL}" stroke="none"/><path d="M{f(cx)} {f(cy)}m0 {f(-hole*.62)}a{f(hole*.62)} {f(hole*.62)} 0 0 1 0 {f(hole*1.24)}Z" fill="{LIT}" stroke="none"/><circle cx="{f(cx)}" cy="{f(cy)}" r="{f(hole*.13)}" fill="{INK}" stroke="none"/>')
    g.append("</g></g>"); return "".join(g)
SHINE="#5a2420"
SP=42
wB=2*R; total=wB*3+BAND+ (2*R)*1.0 +SP*4
x=(W-total)/2; cy=BASE-R
# b
o.append(record(x+R,cy,(x-20,x+BAND+GAP),1.8,"c1")); o.append(neck("b1",x,-30,BASE)); x+=wB+SP
# i
o.append(neck("i",x,XH,BASE)); ix=x+BAND/2; x+=BAND+SP
# b
o.append(record(x+R,cy,(x-20,x+BAND+GAP),1.8,"c2")); o.append(neck("b2",x,-30,BASE)); x+=wB+SP
# a
ax=x+wB-BAND
o.append(record(x+R,cy,(ax-GAP,x+wB+20),1.8,"c3")); o.append(neck("a",ax,XH,BASE,True)); xa=x; x+=wB+SP
# n : arch + legs
defs.append(f'<clipPath id="c4"><path d="M{f(x+BAND+GAP)} 0H{W}V{f(cy)}H{f(x+BAND+GAP)}Z"/></clipPath>')
o.append('<g clip-path="url(#c4)">'+"".join(f'<circle cx="{f(x+R)}" cy="{f(cy)}" r="{f(r)}" stroke-width="{f(w)}"/>' for r,w in ringradii())+'</g>')
o.append(neck("n1",x,XH,BASE)); o.append(neck("n2",x+wB-BAND,cy-1,BASE,True,8)); 
# i-dot: a 45 that hops on the beat
dr=BAND/2; dy=XH-26-dr
o.append(f'<g class="hop"><circle cx="{f(ix)}" cy="{f(dy)}" r="{f(dr*.68)}" stroke-width="{f(dr*.64)}"/></g>')
import txt
_,tw=txt.text("matthew",0,0,100,800,-.02); x_end=x+wB; size=(x_end-xa)/tw*100
d,_=txt.text("matthew",xa-size*.055,XH-46,size*1.02,800,-.02)
extra=f'<path d="{d}" fill="{INK}"/>'
css=f'''.spin{{animation:s 1.8s linear infinite}}@keyframes s{{to{{transform:rotate(360deg)}}}}.hop{{animation:h {BEAT:.4f}s cubic-bezier(.3,0,.4,1) infinite}}@keyframes h{{0%,100%{{transform:translateY(0)}}38%{{transform:translateY(-16px)}}}}@media(prefers-reduced-motion:reduce){{.spin,.hop{{animation:none}}}}'''
if STATIC: css=""
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Matthew Biban"><title>Matthew Biban</title><style>{css}</style><defs>{"".join(defs)}<clipPath id="r"><rect width="{W}" height="{H}" rx="28"/></clipPath></defs><g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="{GROUND}"/>{extra}<g fill="none" stroke="{INK}">{"".join(o)}</g></g></svg>'''
open(sys.argv[1],"w").write(svg); print(sys.argv[1],len(svg)//1024,"KB","xa",round(xa),"xh",round(XH),"loop",round(LOOP,2))
