"""text -> svg path data with Figtree (OFL), so nothing depends on fonts at view time"""
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import functools, pathlib
@functools.lru_cache(None)
def font(w):
    f=TTFont(pathlib.Path(__file__).with_name("figtree.woff2")); return instantiateVariableFont(f,{"wght":w})
def kern_table(f):
    out={}
    try:
        gpos=f["GPOS"].table
        for lk in gpos.LookupList.Lookup:
            for st in lk.SubTable:
                if st.LookupType==9: st=st.ExtSubTable
                if st.LookupType!=2: continue
                cov=st.Coverage.glyphs
                if st.Format==1:
                    for g,ps in zip(cov,st.PairSet):
                        for r in ps.PairValueRecord: out.setdefault((g,r.SecondGlyph),(r.Value1.XAdvance if r.Value1 and hasattr(r.Value1,"XAdvance") else 0))
                else: out.setdefault("cls",[]).append((set(cov),st))
    except KeyError: pass
    return out
@functools.lru_cache(None)
def kt(w): return kern_table(font(w))
def kern(w,a,b):
    k=kt(w)
    if (a,b) in k: return k[(a,b)]
    for cov,st in k.get("cls",[]):
        if a in cov:
            c1=st.ClassDef1.classDefs.get(a,0); c2=st.ClassDef2.classDefs.get(b,0)
            v=st.Class1Record[c1].Class2Record[c2].Value1
            if v and getattr(v,"XAdvance",0): return v.XAdvance
    return 0
def text(s,x,y,size,w=700,track=0,anchor="start"):
    f=font(w); gs=f.getGlyphSet(); cm=f.getBestCmap(); u=f["head"].unitsPerEm; k=size/u
    names=[cm[ord(c)] for c in s]; adv=[]
    for i,n in enumerate(names): adv.append(gs[n].width+track*u+(kern(w,n,names[i+1]) if i+1<len(names) else 0))
    tot=(sum(adv)-track*u)*k; cx=x-(tot if anchor=="end" else tot/2 if anchor=="middle" else 0)
    p=SVGPathPen(gs,ntos=lambda v:f"{v:.1f}".rstrip("0").rstrip("."))
    for n,a in zip(names,adv): gs[n].draw(TransformPen(p,(k,0,0,-k,cx,y))); cx+=a*k
    return p.getCommands(),tot
