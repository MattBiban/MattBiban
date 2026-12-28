import sys,math; import txt
STATIC="static" in sys.argv
W,H=1680,760
GR,INK,SOFT="#f3f6f6","#14181b","#505b61"
BL,ORG,GN="#348bee","#e86a24","#00a888"
f=lambda v:f"{v:.1f}".rstrip("0").rstrip(".")
def T(s,x,y,z,w=600,c=INK,tr=0,a="start"):
    d,_=txt.text(s,x,y,z,w,tr,a); return f'<path d="{d}" fill="{c}"/>'
o=[]
o.append(T("LinkBraid",70,158,140,800,INK,-.025))
o.append(T("All your internet connections,",1610,102,46,500,SOFT,0,"end"))
o.append(T("working at the same time.",1610,162,46,500,SOFT,0,"end"))
CY=476; A=76; P=400; SW=42; CAS=12
XB=760                       # seam, hidden by the button
cols=[BL,ORG,GN]
# braid: y_i = A sin(th+2pi i/3), over/under by sin(2 th)
def seg(i,t0,t1,n=14):
    pts=[]
    for k in range(n+1):
        th=t0+(t1-t0)*k/n; pts.append((XB-P+P*th/(2*math.pi),CY+A*math.sin(th+2*math.pi*i/3)))
    return "M"+"L".join(f"{f(x)} {f(y)}" for x,y in pts)
under,over=[],[]
span=(W-XB)+2*P+40
for i in range(3):
    ph=2*math.pi*i/3; q=math.pi/2
    k0=math.floor(ph/q)-1; k=k0
    while True:
        t0=k*q-ph; t1=t0+q
        if P*t0/(2*math.pi)>span: break
        if t1>0:
            e=.03; z=math.sin(2*(t0+ph+q/2)); d=seg(i,t0-e,t1+e); (over if z>0 else under).append((d,cols[i],seg(i,t0+.12,t1-.12)))
        k+=1
def strand(L,cas): return "".join((f'<path d="{c}" stroke="{GR}" stroke-width="{SW+2*CAS}"/>' if cas else "")+f'<path d="{d}" stroke="{col}" stroke-width="{SW}"/>' for d,col,c in L)
o.append(f'<clipPath id="b"><path d="M{XB+120} 0H{W}V{H}H{XB+120}Z"/></clipPath><g clip-path="url(#b)"><g class="go" fill="none">{strand(under,False)}{strand(over,True)}</g></g>')
# three lines in
names=[("Ethernet",BL,310),("Wi-Fi",ORG,476),("Phone",GN,642)]
order=[0,1,2]
for (n,c,y),k in zip(names,order):
    ye=CY+(k-1)*58
    d=f"M-20 {y}H330C520 {y} 560 {ye} {XB+10} {ye}"
    o.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{SW}"/>')
    if not STATIC: o.append(f'<path class="pk" d="{d}" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="10" stroke-linecap="round" stroke-dasharray="34 226" style="animation-duration:{[1.5,.95,2.1][k]}s"/>')
    _,tw=txt.text(n,0,0,40,700); pw=tw+66
    o.append(f'<rect x="70" y="{y-37}" width="{f(pw)}" height="74" rx="18" fill="#fff" stroke="{INK}" stroke-width="4"/>'+T(n,70+pw/2,y+14,40,700,INK,0,"middle"))
bw,bh=316,214
o.append(f'<rect x="{XB-bw/2-10}" y="{CY-bh/2-10}" width="{bw+20}" height="{bh+20}" rx="54" fill="{GR}"/><rect x="{XB-bw/2}" y="{CY-bh/2}" width="{bw}" height="{bh}" rx="44" fill="{INK}"/>'+T("Combine",XB,CY+20,60,700,"#fff",0,"middle"))
css="" if STATIC else f".go{{animation:g 2.8s linear infinite}}@keyframes g{{to{{transform:translateX({P}px)}}}}.pk{{animation:p 1.5s linear infinite}}@keyframes p{{to{{stroke-dashoffset:-260}}}}@media(prefers-reduced-motion:reduce){{.go,.pk{{animation:none}}.pk{{display:none}}}}"
svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="LinkBraid"><title>LinkBraid: all your internet connections, working at the same time</title><style>{css}</style><defs><clipPath id="r"><rect width="{W}" height="{H}" rx="28"/></clipPath></defs><g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="{GR}"/>{"".join(o)}</g></svg>'
open(sys.argv[1],"w").write(svg); print(len(svg)//1024,"KB")
