import html
class S:
    def __init__(s,sid,w,h,label):
        s.id=sid; s.w=w; s.h=h; s.label=label; s.back=[]; s.mid=[]; s.top=[]; s.nodes={}
    def esc(s,t): return html.escape(str(t),quote=True)
    def band(s,x,y,w,h,label,cls="band"):
        s.back.append(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>')
        if label: s.back.append(f'<text class="bl" x="{x+12}" y="{y+18}">{s.esc(label)}</text>')
    def node(s,key,x,y,w,h,lines,cls="",code=True):
        s.nodes[key]=(x,y,w,h)
        o=[f'<rect class="n {cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="7"/>']
        lh=14; n=len(lines); y0=y+h/2-(n-1)*lh/2+4
        for i,t in enumerate(lines):
            c="tc" if (code and i==0) else "t"
            o.append(f'<text class="{c}" x="{x+w/2}" y="{y0+i*lh:.1f}" text-anchor="middle">{s.esc(t)}</text>')
        s.mid.append("".join(o)); return key
    def dot(s,key,cx,cy,r=9,bold=False):
        s.nodes[key]=(cx-r,cy-r,2*r,2*r)
        s.mid.append(f'<circle class="dot{" end" if bold else ""}" cx="{cx}" cy="{cy}" r="{r}"/>'); return key
    def P(s,key,side,off=0):
        x,y,w,h=s.nodes[key]
        return {"l":(x,y+h/2+off),"r":(x+w,y+h/2+off),"t":(x+w/2+off,y),"b":(x+w/2+off,y+h)}[side]
    def arrow(s,pts,cls="",both=False,head=True):
        d=" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)
        mk="l" if "loop" in cls else ("s" if "soft" in cls else "")
        me=f' marker-end="url(#ah{mk}-{s.id})"' if head else ""
        ms=f' marker-start="url(#as{mk}-{s.id})"' if both else ""
        s.back.append(f'<polyline class="a {cls}" points="{d}"{me}{ms}/>')
    def link(s,a,b,sa="r",sb="l",cls="",offa=0,offb=0,**k):
        s.arrow([s.P(a,sa,offa),s.P(b,sb,offb)],cls,**k)
    def elbow(s,a,sa,b,sb,via,cls="",offa=0,offb=0,**k):
        s.arrow([s.P(a,sa,offa)]+via+[s.P(b,sb,offb)],cls,**k)
    def text(s,x,y,t,cls="tl",anchor="start"):
        s.top.append(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}">{s.esc(t)}</text>')
    def pm(s,key,n,dx=0,dy=0):
        x,y,w,h=s.nodes[key]; cx=x+w-2+dx; cy=y+2+dy
        s.top.append(f'<circle class="pm" cx="{cx}" cy="{cy}" r="10"/><text class="pmt" x="{cx}" y="{cy+4}" text-anchor="middle">{n}</text>')
    def pmxy(s,cx,cy,n):
        s.top.append(f'<circle class="pm" cx="{cx}" cy="{cy}" r="10"/><text class="pmt" x="{cx}" y="{cy+4}" text-anchor="middle">{n}</text>')
    def raw(s,t,layer="mid"): getattr(s,layer).append(t)
    def out(s):
        i=s.id
        def mk(name,cls,start=False):
            p='M0,0 L8,4 L0,8 Z' if not start else 'M8,0 L0,4 L8,8 Z'
            rx=7 if not start else 1
            return f'<marker id="{name}-{i}" viewBox="0 0 8 8" refX="{rx}" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path class="{cls}" d="{p}"/></marker>'
        defs="<defs>"+mk("ah","ahp")+mk("ahl","ahpl")+mk("ahs","ahps")+mk("as","ahp",True)+mk("asl","ahpl",True)+mk("ass","ahps",True)+"</defs>"
        return f'<svg class="dg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}" role="img" aria-label="{s.esc(s.label)}">{defs}{"".join(s.back)}{"".join(s.mid)}{"".join(s.top)}</svg>'
