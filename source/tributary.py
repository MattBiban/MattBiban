import sys,random,math; import txt
STATIC="static" in sys.argv
W,H=1680,800
GR,WELL,TX,DIM,FAINT,FOAM,PINK,OR="#0b090b","#1d1a1d","#f6eff3","#b3a9af","#968c93","#d6b0c4","#ff5c9e","#ff9d47"
f=lambda v:f"{v:.1f}".rstrip("0").rstrip(".")
def T(s,x,y,z,w=600,c=TX,tr=0,a="start"):
    d,_=txt.text(s,x,y,z,w,tr,a); return f'<path d="{d}" fill="{c}"/>'
o=[]
o.append(T("Tributary",70,158,140,800,TX,-.025))
o.append(T("Every app gets a fader.",1610,102,46,500,DIM,0,"end"))
o.append(T("You and your stream hear different mixes.",1610,162,46,500,DIM,0,"end"))
# sources and mixes
src=[("Mic",322),("Game",438),("Music",554),("Voice chat",670)]
X0,X1=486,1216
mix=[("You",PINK,[1,2,3],350),("Your call",OR,[0],520),("Your stream",OR,[0,1,2],676)]
wid=[24,28,24,22]
BEAT=60/112; LOOP=16*BEAT
random.seed(7)
# loudness of each source over the loop: mic talks in phrases, game bursts, music pumps on the beat, chat answers
N=64
def env(i):
    e=[]
    for k in range(N):
        t=k*LOOP/N; b=t/BEAT; bar=int(b//4)
        if i==2: v=.95-.55*(b%1)**.6 if (b%1)>.05 else 1
        elif i==0: v=(.55+.45*random.random()) if bar in(0,2) and (b%4)<3.4 else .1
        elif i==3: v=(.5+.5*random.random()) if bar in(1,3) and (b%4)<3 else .08
        else: v=max(.22,1-((b+1.5)%2.5)/1.6) if bar!=1 else .3+.15*random.random()
        e.append(v)
    e.append(e[0]); return e
E=[env(i) for i in range(4)]
def anim(attr,vals): 
    return "" if STATIC else f'<animate attributeName="{attr}" dur="{LOOP:.3f}s" repeatCount="indefinite" values="{";".join(f(v) for v in vals)}"/>'
defs=[f'<linearGradient id="{n}" gradientUnits="userSpaceOnUse" x1="{X0}" x2="{X1}" y1="0" y2="0"><stop offset="0" stop-color="{FOAM}" stop-opacity="0"/><stop offset=".05" stop-color="{FOAM}"/><stop offset=".42" stop-color="{c}"/></linearGradient>' for n,c in(("gp",PINK),("go",OR))]
defs.append(f'<radialGradient id="bg" cx=".62" cy=".6" r=".8"><stop offset="0" stop-color="#1b161a"/><stop offset="1" stop-color="{GR}"/></radialGradient>')
paths=[]; bars=[]
for name,c,ins,cy in mix:
    gap=7; tot=sum(wid[i] for i in ins)+gap*(len(ins)-1); y=cy-tot/2
    bars.append((name,c,ins,cy,tot))
    for i in ins:
        yy=y+wid[i]/2; y+=wid[i]+gap
        sy=src[i][1]+(-7 if c==PINK else 7)*(1 if len([m for m in mix if i in m[2]])>1 else 0)
        d=f"M{X0} {f(sy)}C{X0+330} {f(sy)} {X1-370} {f(yy)} {X1} {f(yy)}"
        paths.append((c,i,d,wid[i]))
paths.sort(key=lambda p:p[0]!=PINK)
for c,i,d,w in paths:
    g="gp" if c==PINK else "go"
    o.append(f'<path d="{d}" stroke="url(#{g})" stroke-opacity=".2" stroke-width="{w}" fill="none"/>')
    o.append(f'<path d="{d}" stroke="url(#{g})" stroke-opacity=".93" stroke-width="{f(w*.6)}" fill="none">{anim("stroke-width",[3+(w-5)*v for v in E[i]])}</path>')
    if not STATIC: o.append(f'<path class="flow" d="{d}" stroke="#fff" stroke-opacity=".3" stroke-width="5" stroke-linecap="round" stroke-dasharray="44 276" fill="none" style="animation-delay:-{i*.7+(.4 if c==OR else 0):.1f}s"/>')
for i,(n,y) in enumerate(src):
    c=OR if i==0 else PINK; x=70; L=348
    o.append(T(n,x,y-14,44,600)); fy=y+18
    knob=[.8,.66,.5,.72][i]
    o.append(f'<rect x="{x}" y="{fy}" width="{L}" height="9" rx="4.5" fill="#2b272b"/><rect x="{x}" y="{fy}" width="{f(L*knob)}" height="9" rx="4.5" fill="{c}" fill-opacity=".38"/>')
    o.append(f'<rect x="{x}" y="{fy}" width="{f(L*knob*.6)}" height="9" rx="4.5" fill="{c}">{anim("width",[L*knob*(.12+.86*v) for v in E[i]])}</rect><rect x="{f(x+L*knob-5)}" y="{fy-10}" width="11" height="29" rx="3.5" fill="{TX}"/>')
    o.append(f'<circle cx="{X0-6}" cy="{y}" r="6" fill="{TX}"/>')
for name,c,ins,cy,tot in bars:
    o.append(f'<rect x="{X1+8}" y="{f(cy-tot/2-6)}" width="9" height="{f(tot+12)}" rx="4.5" fill="{c}"/>')
    o.append(T(name,X1+52,cy+17,54,700))
css="" if STATIC else ".flow{animation:f 2.6s linear infinite}@keyframes f{to{stroke-dashoffset:-320}}@media(prefers-reduced-motion:reduce){.flow{display:none}}"
svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Tributary"><title>Tributary: every app gets a fader, and you and your stream hear different mixes</title><style>{css}</style><defs>{"".join(defs)}<clipPath id="r"><rect width="{W}" height="{H}" rx="28"/></clipPath></defs><g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#bg)"/>{"".join(o)}</g></svg>'
open(sys.argv[1],"w").write(svg); print(len(svg)//1024,"KB")
