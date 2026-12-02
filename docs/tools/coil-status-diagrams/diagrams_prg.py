"""진도코드의 자리: 계산 값으로 두기, 그리고 제거하기."""
from svgkit import S
from diagrams_asis import CODES, PRGN

def prg_tree():
    """진도 22개(윗줄)와 그 아래 작업진행상태 56개. 아래 코드가 하나뿐인 진도 11개를 색칠한다."""
    L=list(PRGN); pitch=54; x0=31; w=46
    s=S("pt",1250,372,"진도코드 22개와 그 아래의 작업진행상태 56개")
    s.text(30,22,"윗줄: 진도코드 22개","th"); s.text(190,22,"아랫줄: 그 밑의 작업진행상태 56개. 아랫줄의 첫 글자가 윗줄입니다.","tl2")
    for i,p in enumerate(L):
        x=x0+i*pitch; kids=[c for c in CODES if c[0]==p]; one=len(kids)==1
        assert len(kids)==PRGN[p]
        s.node(f"p{p}",x,36,w,30,[p],"warnb" if one else "endn")
        s.raw(f'<line class="grid" x1="{x+w/2}" y1="66" x2="{x+w/2}" y2="78"/>',"back")
        for k,c in enumerate(kids): s.node(f"c{c}",x,78+k*20,w,17,[c],"warnb" if one else "lraw")
    X=700
    for k,(n,t) in enumerate([("56 / 56","작업진행상태의 첫 글자가 진도코드와 같습니다"),("11 / 22","아래 코드가 하나뿐인 진도 (색칠). 같은 상태를 두 코드로 적습니다"),("3 / 11","그 11쌍 가운데 이름까지 같은 쌍 (P · Q · S)")]):
        y=196+k*44
        s.raw(f'<text class="bign" x="{X+118}" y="{y+8}" text-anchor="end">{n}</text>',"top"); s.text(X+134,y+4,t,"t")
    s.text(30,356,"진도코드를 알면 작업진행상태를 모르지만, 작업진행상태를 알면 진도코드는 언제나 압니다.","tn")
    return s.out()

def prg_flow():
    s=S("pf",1250,330,"진도코드를 따로 적는 지금과 계산하는 바꾼 뒤")
    s.raw('<rect class="n ghost" x="14" y="14" width="590" height="270" rx="12"/><rect class="n ghost" x="634" y="14" width="602" height="270" rx="12"/>',"back")
    s.text(34,42,"지금","th"); s.text(80,42,"두 칸에 따로 적습니다 (따로 저장한다고 보고 그렸습니다)","tl2")
    s.text(654,42,"바꾼 뒤","th"); s.text(716,42,"한 칸만 적고, 진도는 계산합니다","tl2")
    s.node("pg",34,128,150,64,["프로그램 여러 곳","상태가 바뀔 때마다"],"lwht",code=False)
    s.node("a",250,70,150,56,["진도코드","J"],"warnb"); s.node("b",250,196,150,56,["작업진행상태","J1"],"endn")
    s.elbow("pg","r","a","l",[(216,160),(216,98)]); s.elbow("pg","r","b","l",[(216,160),(216,224)])
    s.node("e1",462,70,124,56,["SAP ERP","J"],"lwht",code=False); s.node("l1",462,196,124,56,["L2 (추정)","J1"],"lwht",code=False)
    s.link("a","e1"); s.link("b","l1")
    s.arrow([(325,126),(325,196)],cls="loop dash",both=True); s.text(333,165,"어긋날 수 있습니다","tll")
    s.node("src",654,118,180,84,["원본 한 칸","1안 · 3안: 작업진행상태 J1","2안: 포장 · 1 대기"],"step",code=False)
    s.node("cv",884,128,130,64,["변환 표 (한 곳)","첫 글자 → 진도"],"ghost",code=False)
    s.link("src","cv")
    s.node("o1",1064,70,152,56,["SAP ERP","J · 값과 시점 그대로"],"lwht",code=False); s.node("o2",1064,196,152,56,["옛 화면 · 리포트","계산한 진도 칸을 읽음"],"lwht",code=False)
    s.elbow("cv","r","o1","l",[(1038,160),(1038,98)]); s.elbow("cv","r","o2","l",[(1038,160),(1038,224)])
    s.text(744,232,"진도 칸을 고치는 프로그램은 없습니다","tll","middle")
    s.text(30,312,"바꾼 뒤에도 ERP가 받는 글자와 받는 때는 같습니다. 달라지는 것은 그 글자를 만드는 곳이 한 곳이 된다는 점입니다.","tn")
    return s.out()

ROLES=[("큰 구분: 지금 어디쯤입니까","2안 · 3안: 구간과 작업   /   1안: 계산한 진도 글자","step","MES 안에서는 없어도 됩니다"),
("보류 중 표시 (진도 L)","보류 표: 몇 건이 걸렸고 어디서 막는지","hold","MES 안에서는 없어도 됩니다"),
("조회 조건 · 재공 집계","2안 · 3안: 작업 · 구간   /   1안: 계산한 진도 칸","step","MES 안에서는 없어도 됩니다"),
("SAP ERP에 보내는 값","변환 표에서 계산해 지금과 같이 보냅니다","endn","바깥과의 약속이라 남깁니다")]
def prg_roles():
    s=S("pr",1250,56+len(ROLES)*58+8,"진도코드가 하던 일과 그 일을 맡는 곳")
    s.text(30,30,"진도코드가 하던 일","th"); s.text(420,30,"바꾼 뒤에 맡는 곳","th"); s.text(930,30,"진도코드를 따로 둘 이유","th")
    for i,(a,b,cls,c) in enumerate(ROLES):
        y=46+i*58
        s.node(f"a{i}",30,y,300,44,[a],"lwht",code=False); s.node(f"b{i}",420,y,440,44,[b],cls,code=False); s.link(f"a{i}",f"b{i}")
        s.node(f"c{i}",930,y,290,44,[c],"endn" if i==3 else "ghost",code=False)
    return s.out()

STAIRS=[("1","따로 적지 않습니다","진도는 계산 값이 됩니다",["고칠 곳: 진도 칸을 고치던 MES 프로그램","바깥: 받는 값과 때가 같습니다","언제: 가동 때 (세 안 모두)"],"step"),
("2","MES 화면 · 조회에서 뺍니다","사람은 구간과 작업을 봅니다",["고칠 곳: MES 화면, 조회 조건, 리포트","바깥: 받는 값과 때가 같습니다","언제: 2안 · 3안은 가동 때, 1안은 하지 않습니다"],"o3"),
("3","ERP에도 보내지 않습니다","진도코드가 완전히 없어집니다",["고칠 곳: ERP 인터페이스, ERP 안에서 글자를 쓰는 곳","바깥: ERP를 고치고 함께 시험합니다","언제: ERP 인터페이스를 다시 정할 때"],"warnb")]
def prg_stairs():
    s=S("ps",1250,372,"진도코드를 제거하는 세 계단")
    for i,(n,t,sub,xs,cls) in enumerate(STAIRS):
        x=30+i*408; y=170-i*62; h=330-y
        s.raw(f'<rect class="n {cls}" x="{x}" y="{y}" width="374" height="{h}" rx="10"/>')
        s.raw(f'<circle class="pm" cx="{x+26}" cy="{y+28}" r="13"/><text class="pmt" x="{x+26}" y="{y+33}" text-anchor="middle">{n}</text>',"top")
        s.text(x+50,y+25,t,"th"); s.text(x+50,y+43,sub,"tl2")
        for k,v in enumerate(xs): s.text(x+20,y+74+k*22,v,"t")
        if i<2: s.arrow([(x+374,y+30),(x+391,y+30),(x+391,y-32),(x+408,y-32)])
    s.text(30,30,"계단을 오를수록 진도코드가 덜 쓰입니다","th"); s.text(30,50,"셋째 계단만 바깥 시스템을 고칩니다","tl2")
    s.text(30,356,"첫째와 둘째 계단은 MES 안의 일입니다. 셋째 계단은 ERP가 그 글자로 무엇을 하는지 조사한 뒤에 정합니다.","tn")
    return s.out()

LV=["없음","낮음","중간","높음"]
RM=[("SAP ERP 인터페이스",2,"진도 칸을 빼거나 다른 값(구간 · 작업)으로 바꿉니다. ERP와 함께 고치고 시험합니다","확인됨: 지금 보냅니다"),
("ERP 안에서 글자를 쓰는 곳",None,"조회만 하면 낮음, 그 글자로 판단하면 높음입니다","조사 필요"),
("물류 L2 · 제어 L2",None,"작업진행상태만 쓰면 없음, 진도를 쓰면 고칩니다","조사 필요"),
("MES 화면 · 조회 조건",1,"2안 · 3안은 이미 작업 · 구간을 읽습니다. 1안은 조건을 작업진행상태 묶음으로 바꿉니다","이 제안의 판단"),
("리포트 · 재공 집계",1,"진도별 집계를 구간 · 작업별로 바꿉니다. 지난 숫자와 이으려면 대응표를 둡니다","이 제안의 판단"),
("지난 이력 데이터",0,"지우지 않습니다. 옛 진도 글자는 이력에 그대로 남습니다","이 제안의 판단"),
("현장 용어 · 교육",1,"'L 걸렸다'를 '종합판정, 보류 1건'으로 바꿔 말합니다","이 제안의 판단")]
def prg_remove():
    s=S("prm",1250,70+len(RM)*46,"진도코드를 완전히 제거하면 고칠 곳")
    s.text(30,34,"어디에서","th"); s.text(290,34,"고칠 양","th"); s.text(400,34,"생기는 일","th"); s.text(1080,34,"근거","th")
    for i,(nm,l,n,src) in enumerate(RM):
        y=50+i*46
        if i<3: s.raw(f'<rect class="mband" x="20" y="{y}" width="1210" height="46"/>',"back")
        s.text(30,y+28,nm,"tl")
        if l is None: s.raw(f'<rect class="n ghost" x="290" y="{y+7}" width="70" height="32" rx="6"/><text class="lvt" x="325" y="{y+28}" text-anchor="middle">조사</text>')
        else: s.raw(f'<rect class="lv lv{l}" x="290" y="{y+7}" width="70" height="32" rx="6"/><text class="lvt lv{l}" x="325" y="{y+28}" text-anchor="middle">{LV[l]}</text>')
        s.text(400,y+28,n,"t"); s.text(1080,y+28,src,"tl2")
    return s.out()
