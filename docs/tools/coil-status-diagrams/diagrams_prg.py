"""진도코드의 자리: 계산 값으로 두기, 그리고 제거하기."""
from svgkit import S
from diagrams_asis import CODES, PRGN

def prg_tree():
    """진도 22개(윗줄)와 그 아래 작업진행상태 56개. 아래 코드가 하나뿐인 진도 11개를 색칠한다."""
    L=list(PRGN); pitch=54; x0=31; w=46
    s=S("pt",1250,372,"진도코드 22개와 그 아래의 작업진행상태 56개")
    s.text(30,22,"윗줄: 진도코드 22개","th"); s.text(190,22,"아랫줄: 그 밑의 작업진행상태 56개. 코드 표에서 아랫줄의 첫 글자가 윗줄입니다.","tl2")
    for i,p in enumerate(L):
        x=x0+i*pitch; kids=[c for c in CODES if c[0]==p]; one=len(kids)==1
        assert len(kids)==PRGN[p]
        s.node(f"p{p}",x,36,w,30,[p],"warnb" if one else "endn")
        s.raw(f'<line class="grid" x1="{x+w/2}" y1="66" x2="{x+w/2}" y2="78"/>',"back")
        for k,c in enumerate(kids): s.node(f"c{c}",x,78+k*20,w,17,[c],"warnb" if one else "lraw")
    X=700
    for k,(n,t) in enumerate([("56 / 56","코드 표에서 첫 글자가 진도코드인 작업진행상태 (코일 데이터는 확인 전)"),("11 / 22","아래 코드가 하나뿐인 진도 (색칠). 같은 자리를 두 코드로 적습니다"),("3 / 11","그 11쌍 가운데 이름이 글자 그대로 같은 쌍 (P · Q · S)")]):
        y=196+k*44
        s.raw(f'<text class="bign" x="{X+118}" y="{y+8}" text-anchor="end">{n}</text>',"top"); s.text(X+134,y+4,t,"t")
    s.text(30,356,"코드 표로 보면 작업진행상태를 알 때 진도코드는 언제나 정해집니다. 색칠하지 않은 11글자의 묶음도 첫 글자에서 나옵니다.","tn")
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
    s.node("cv",876,128,146,64,["진도 계산 (한 곳)","나가는 작업진행상태의","첫 글자"],"ghost",code=False)
    s.node("hs",876,226,146,44,["보낸 글자와 시각을","이력에 남깁니다"],"lwht",code=False); s.link("cv","hs","b","t",cls="soft dash")
    s.link("src","cv")
    s.node("o1",1064,70,152,56,["SAP ERP","J · 값과 때를 지금과 같게"],"lwht",code=False); s.node("o2",1064,196,152,56,["옛 화면 · 리포트","계산한 진도 칸을 읽음"],"lwht",code=False)
    s.elbow("cv","r","o1","l",[(1042,160),(1042,98)]); s.elbow("cv","r","o2","l",[(1042,160),(1042,224)])
    s.text(744,226,"업무 프로그램은 진도를 고치지 않습니다","tll","middle"); s.text(744,242,"상태를 넘기는 프로그램 한 곳만 만듭니다","tl2","middle")
    s.text(30,312,"ERP가 받는 글자와 받는 때는 지금과 같게 맞춥니다. 어긋난 코일이 없는지, 무엇을 계기로 보내는지를 먼저 확인합니다.","tn")
    return s.out()

ROLES=[("큰 구분: 지금 어디쯤입니까","2안 · 3안: 구간 · 작업 · 단계   /   1안: 계산한 진도 글자","step"),
("종합판정 자리 표시 (L)","작업 '종합판정' + 보류 표. 보류 여부는 보류 표가 답합니다","hold"),
("조회 조건 · 재공 집계","새 집계는 작업 · 단계로. 옛 22구분과 이어 볼 것은 계산한 글자로","step"),
("업무 순서 (순차)","작업 표의 순서","step"),
("화면마다 다른 범위와 이름","적용 범위 표 (예: 제품종합결과조회의 9글자)","step"),
("SAP ERP에 보내는 값","한 곳에서 계산해 지금과 같게 보냅니다","endn")]
def prg_roles():
    n=len(ROLES); s=S("pr",1250,46+n*52+52,"진도코드가 하던 일과 그 일을 맡는 곳")
    s.text(30,30,"진도코드가 하던 일","th"); s.text(400,30,"바꾼 뒤에 맡는 곳","th"); s.text(930,30,"따로 적는 칸이 필요합니까","th")
    for i,(a,b,cls) in enumerate(ROLES):
        y=46+i*52
        s.node(f"a{i}",30,y,290,40,[a],"lwht",code=False); s.node(f"b{i}",400,y,460,40,[b],cls,code=False); s.link(f"a{i}",f"b{i}")
    s.node("c0",930,46,290,(n-1)*52-12,["필요 없습니다","계산한 글자를 읽거나","새 자리가 맡습니다"],"ghost",code=False)
    s.node("c1",930,46+(n-1)*52,290,40,["값은 남깁니다 (바깥과의 약속)"],"endn",code=False)
    y=46+n*52+14
    s.text(30,y,"공정별 재공은 진도 글자로 원래 볼 수 없었습니다. E · F · G · H를 모든 공정이 함께 씁니다.","tn")
    s.text(30,y+20,"글자와 작업은 1:1이 아닙니다. 하나씩 대응하는 것은 22글자 중 6글자(D · J · K · L · T · Z)입니다.","tn")
    return s.out()

STAIRS=[("1","따로 적지 않습니다","한 곳에서 계산합니다",["고칠 곳: 진도 칸을 고치던 MES 프로그램","바깥: 받는 값과 때를 지금과 같게 맞춥니다","언제: 가동 때 (세 안 모두)"],"step"),
("2","MES의 조건 · 집계에서 뺍니다","사람은 구간 · 작업 · 단계를 봅니다",["고칠 곳: MES 화면, 조회 조건, 리포트","표시: 이행 기간에는 글자를 작게 함께 보여줍니다","언제: 2안 · 3안은 가동 때, 1안은 하지 않습니다"],"o3"),
("3","ERP에도 보내지 않습니다","진도코드가 완전히 없어집니다",["고칠 곳: ERP 인터페이스, ERP 안에서 글자를 쓰는 곳","함께 끝낼 것: L2 확인, 진도별 집계 옮기기","언제: ERP 인터페이스를 다시 정할 때"],"warnb")]
def prg_stairs():
    s=S("ps",1250,376,"진도코드를 제거하는 세 계단")
    for i,(n,t,sub,xs,cls) in enumerate(STAIRS):
        x=30+i*408; y=170-i*62; h=318-y
        s.raw(f'<rect class="n {cls}" x="{x}" y="{y}" width="374" height="{h}" rx="10"/>')
        s.raw(f'<circle class="pm" cx="{x+26}" cy="{y+28}" r="13"/><text class="pmt" x="{x+26}" y="{y+33}" text-anchor="middle">{n}</text>',"top")
        s.text(x+50,y+25,t,"th"); s.text(x+50,y+43,sub,"tl2")
        for k,v in enumerate(xs): s.text(x+20,y+74+k*22,v,"t")
        if i<2: s.arrow([(x+374,y+30),(x+391,y+30),(x+391,y-32),(x+408,y-32)])
    s.text(30,30,"계단을 오를수록 진도코드가 덜 쓰입니다","th"); s.text(30,50,"셋째 계단만 바깥 시스템을 고칩니다","tl2")
    s.text(30,344,"첫째와 둘째 계단은 MES 안의 일입니다. 셋째 계단은 ERP가 그 글자로 무엇을 하는지 조사한 뒤에 정합니다.","tn")
    s.text(30,364,"S/4HANA 전환은 인터페이스를 저절로 바꾸지 않습니다. 전환 범위에 넣을지를 따로 정해야 합니다.","tn")
    return s.out()

LV=["없음","낮음","중간","높음"]
RM=[("SAP ERP 인터페이스",2,"진도 칸을 빼거나 다른 값(구간 · 작업)으로 바꿉니다. ERP와 함께 고치고 시험합니다","확인됨: 지금 보냅니다"),
("ERP 안에서 글자를 쓰는 곳",None,"조회만 하면 낮음, 그 글자로 판단하면 높음입니다","조사 필요"),
("물류 L2 · 제어 L2",None,"작업진행상태만 쓰면 없음, 진도를 쓰면 고칩니다","조사 필요"),
("MES 화면 · 조회 조건",1,"2안 · 3안은 이미 작업 · 단계를 읽습니다. 1안은 조건을 작업진행상태 묶음으로 바꿉니다","이 제안의 판단"),
("리포트 · 재공 집계",2,"옛 22구분의 숫자는 작업 · 단계로 다시 만들 수 없습니다. 새 기준으로 다시 시작합니다","이 제안의 판단"),
("지난 이력 데이터",0,"지우지 않습니다. 옛 진도 글자는 이력에 그대로 남습니다","이 제안의 판단"),
("현장 용어 · 교육",1,"글자로 부르던 자리를 작업 이름으로 부릅니다 (예: L → 종합판정)","현업 확인 필요")]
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
