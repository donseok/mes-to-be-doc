"""제안서용 도식: 다른 시스템과의 관계, 두 안(최소 변경 / 획기적 변경), 비교와 판단."""
import math
from svgkit import S
from diagrams_asis import CODES, _cols, LX, CW

def sysmap():
    s=S("sm",1250,430,"진도코드와 작업진행상태를 쓰는 시스템")
    s.node("mes",455,150,340,130,["MES · 코일 상태","진도코드 22개","작업진행상태 56개"],"endn")
    def ext(k,x,y,t,sub,cls="lwht"): s.node(k,x,y,270,96,[t]+sub,cls)
    ext("erp",40,36,"SAP ERP",["재고 · 영업 진도 조회 (추정)","S/4HANA 전환 예정"])
    ext("scr",40,300,"MES 화면 · 리포트",["조회 조건 · 정렬 · 집계","재구축 때 어차피 새로 만듦"],"ghost")
    ext("lg",940,36,"물류 L2",["야드 · 크레인 · 이송 (추정)","어느 코드를 쓰는지 조사 필요"])
    ext("ct",940,300,"제어 L2",["라인 설비 제어","어느 코드를 쓰는지 조사 필요"])
    s.elbow("mes","l","erp","r",[(380,215),(380,84)]); s.text(175,152,"진도코드를 받음 (확인됨)","tl","middle")
    s.elbow("mes","l","scr","r",[(380,215),(380,348)],cls="soft dash")
    s.elbow("mes","r","lg","l",[(870,215),(870,84)],both=True); s.text(1075,152,"일부 사용 (주고받는 방향 미확인)","tl","middle")
    s.elbow("mes","r","ct","l",[(870,215),(870,348)],both=True); s.text(1075,290,"일부 사용 (주고받는 방향 미확인)","tl","middle")
    s.text(625,330,"쓰는 방식에 따라 고칠 때의 위험이 다릅니다 (시스템별 방식은 조사 뒤 표시)","th","middle")
    for i,(t,sub,cls) in enumerate([("보여 주기만","위험 낮음","step"),("값을 보고 판단","위험 중간","hold"),("값을 보내 옴","위험 높음","warnb")]):
        s.node(f"u{i}",455+i*116,346,108,52,[t,sub],cls,code=False)
    return s.out()

ERPG="ABCDEFGHIJKLMNPQRSTUWZ"
LOG=["D1","F1","K1","N1","N2","N3","P1","Q1","R1","R2","S1","T1","T2","U1","U2","U3","U4","W1","W2"]
CTL=["E1","F1","G1","G2","G3","H1","H2","H3","H4","J1"]
def usemap():
    RH=30; y0=58
    s=S("um",1250,y0+3*RH+110,"시스템별로 걸려 있는 코드 (추정)")
    _cols(s,y0,3*RH)
    s.text(LX+56*CW+26,y0-18,"코드 수","tl2","middle")
    def row(r,name,n): 
        y=y0+r*RH; s.text(LX-10,y+19,name,"t","end"); s.raw(f'<line class="grid" x1="{LX}" y1="{y+RH}" x2="{LX+56*CW}" y2="{y+RH}"/>',"back"); s.text(LX+56*CW+26,y+19,n,"tc","middle"); return y
    y=row(0,"SAP ERP","22글자")
    i=0
    for ch in ERPG:
        n=sum(1 for c in CODES if c[0]==ch)
        s.raw(f'<rect class="n attr" x="{LX+i*CW+2.5}" y="{y+6}" width="{n*CW-5}" height="{RH-12}" rx="3"/>'); i+=n
    y=row(1,"물류 L2 (추정)","19")
    for c in LOG: s.raw(f'<rect class="n hold est" x="{LX+CODES.index(c)*CW+2.5}" y="{y+6}" width="{CW-5}" height="{RH-12}" rx="3"/>')
    y=row(2,"제어 L2 (추정)","10")
    for c in CTL: s.raw(f'<rect class="n warnb est" x="{LX+CODES.index(c)*CW+2.5}" y="{y+6}" width="{CW-5}" height="{RH-12}" rx="3"/>')
    # bundles
    yb=y0+3*RH+26
    def bundle(a,b,t,sub):
        xa=LX+CODES.index(a)*CW+2; xb=LX+(CODES.index(b)+1)*CW-2
        s.raw(f'<polyline class="a soft" points="{xa},{yb-8} {xa},{yb} {xb},{yb} {xb},{yb-8}"/>',"back")
        s.text((xa+xb)/2,yb+18,t,"tl","middle"); s.text((xa+xb)/2,yb+34,sub,"tl2","middle")
    bundle("A1","C3","묶음 2 · 입고 · 판정","바깥은 ERP만"); bundle("D1","K1","묶음 4 · 공정","제어 L2 · 물류 L2"); bundle("L1","LW","묶음 1 · 보류","ERP에는 L 한 글자 (N3은 N)"); bundle("M1","Z1","묶음 3 · 출하 · 이송","물류 L2")
    s.text(20,yb+70,"같은 글자 안에서 작업진행상태가 바뀌어도 ERP가 받는 진도 글자는 그대로입니다. L2 두 줄은 코드 이름으로 짐작한 것입니다.","tn")
    return s.out()

def contract():
    s=S("ctr",1250,360,"바깥과의 약속은 그대로 두고 안쪽만 바꾼다")
    s.text(170,26,"MES 안쪽","th","middle"); s.text(520,26,"변환 표 (한 곳에서만)","th","middle"); s.text(800,26,"바깥과의 약속","th","middle"); s.text(1090,26,"다른 시스템","th","middle")
    s.node("i1",30,58,280,110,["1안 · 최소 변경","옛 코드를 그대로 저장","+ 보류 표 · 속성 칸"],"attr")
    s.node("i2",30,214,280,110,["2안 · 획기적 변경","작업 × 단계 · 여정","+ 보류 표 · 속성 칸"],"step")
    s.node("t1",410,78,220,70,["보류 코드 12개만 계산","나머지는 그대로 통과"],"ghost",code=False)
    s.node("t2",410,234,220,70,["56개 전부 계산","작업 · 단계 · 보류 → 옛 코드"],"ghost",code=False)
    s.node("c",710,58,180,266,["PRG_CD","WK_PRG_STS","","값 그대로","바뀌는 시점 그대로"],"endn")
    s.link("i1","t1"); s.link("i2","t2"); s.arrow([(630,113),(710,113)]); s.arrow([(630,269),(710,269)])
    for i,(t,sub) in enumerate([("SAP ERP","진도 한 글자"),("물류 L2","이동 대상 판단"),("제어 L2","라인 작업")]):
        s.node(f"e{i}",980,58+i*93,230,80,[t,sub],"lwht"); s.arrow([(890,98+i*93),(980,98+i*93)])
    s.text(625,350,"두 안 모두 바깥에서 보는 값은 같습니다. 달라지는 것은 그 값을 저장하느냐, 계산하느냐입니다.","tn","middle")
    return s.out()

def opt1():
    s=S("o1",1250,340,"1안: 코드는 그대로 두고 옆에 덧붙인다")
    s.text(30,26,"코일 한 줄","th"); s.text(112,26,"작업진행상태는 그대로 저장합니다. 진도코드는 그 첫 글자로 계산합니다","tl2")
    x=30
    for k,(t,v,cls,w) in enumerate([("진도코드 (계산)","G","ghost",124),("작업진행상태","G1","endn",130)]):
        s.node(f"k{k}",x,40,w,64,[t,v],cls); x+=w+6
    x+=24; xa=x
    for k,(t,v) in enumerate([("현공정","냉연"),("물품형태","반제품"),("위치","냉연 입측"),("통관 · 용도 · 매출","각자 한 칸"),("종료사유","(진행 중)")]):
        w=150 if k!=3 else 170
        s.node(f"a{k}",x,40,w,64,[t,v],"step new",code=False); x+=w+6
    s.text((xa+x)/2,124,"새로 덧붙이는 코일 정보 칸. 이 정보는 앞으로 코드로 만들지 않습니다","tll","middle")
    for k,(t,sub,cls) in enumerate([("보류 표","코일 1 : 보류 여러 건","hold"),("전이 표","코드 56개의 다음 갈 곳","step"),("이력","누가 언제 무엇을","ghost")]):
        s.node(f"t{k}",30+k*250,190,220,70,[t,sub],cls); s.arrow([(30+k*250+110,150),(30+k*250+110,190)],cls="soft dash",head=False)
    s.raw('<line class="a soft dash" x1="140" y1="150" x2="640" y2="150"/><line class="a soft dash" x1="225" y1="104" x2="225" y2="150"/>',"back")
    s.text(830,180,"지키는 약속 세 가지","th")
    for k,t in enumerate(["1  진도코드 22글자는 그대로 두고 새 글자를 만들지 않습니다","2  새 대기 지점은 작업진행상태에만 더합니다","3  장소 · 품질 · 보류는 코드로 만들지 않습니다"]):
        s.node(f"r{k}",830,194+k*46,390,38,[t],"lwht",code=False)
    s.text(30,300,"보류 코드 12개(L2, LA~LW, N3)는 보류 표에서 대표 한 건을 골라 계산합니다. 지금 규칙을 조사해 같은 값이 나가게 맞춥니다.","tn")
    return s.out()

def _pie(cx,cy,r,f,cls):
    if f<=0: return f'<circle class="hv0" cx="{cx}" cy="{cy}" r="{r}"/>'
    if f>=1: return f'<circle class="hv1 {cls}" cx="{cx}" cy="{cy}" r="{r}"/>'
    a=2*math.pi*f; x=cx+r*math.sin(a); y=cy-r*math.cos(a)
    return f'<circle class="hv0" cx="{cx}" cy="{cy}" r="{r}"/><path class="hv1 {cls}" d="M{cx},{cy} L{cx},{cy-r} A{r},{r} 0 {1 if f>0.5 else 0} 1 {x:.1f},{y:.1f} Z"/>'
HV=[("1 섞인 정보",.5,"코드는 섞인 채 멈춤. 진짜 값은 새 칸에",1,"물음마다 자리가 따로"),
("2 코드 발번",.5,"공정 · 장소 · 검사는 0. 새 대기 지점은 발번",1,"발번 없음"),
("3 가려지는 보류",1,"여러 건, 어디서나. 바깥엔 대표 한 건",1,"여러 건, 어디서나, 막는 자리 지정"),
("4 프로그램 속 흐름",.75,"전이 표로 나옴. 공정 고리는 남음",1,"여정에 다음 일이 적힘"),
("5 화면마다 다른 말",.75,"뜻은 한 곳. 56개는 계속 외움",1,"다섯 단계만 알면 됨")]
def harvey(only=None):
    s=S("hv"+str(only or ""),1250,70+len(HV)*56,"문제 다섯 가지가 풀리는 정도")
    s.text(30,30,"문제","th")
    if only!=2: s.text(330,30,"1안 · 최소 변경","th")
    if only!=1: s.text(790 if only is None else 330,30,"2안 · 획기적 변경","th")
    for i,(p,f1,n1,f2,n2) in enumerate(HV):
        y=50+i*56; s.raw(f'<line class="grid" x1="30" y1="{y}" x2="1220" y2="{y}"/>',"back")
        s.text(30,y+33,p,"tl")
        if only!=2: s.raw(_pie(350,y+28,16,f1,"a")); s.text(380,y+33,n1,"t")
        if only!=1:
            x=810 if only is None else 350
            s.raw(_pie(x,y+28,16,f2,"b")); s.text(x+30,y+33,n2,"t")
    return s.out()

SC=["새 도금 라인","출하 전 재검사 신설","품질 검사항목 추가","새 물류기지","원자재 위탁가공 시작","새 판정 종류","공정 안에 새 대기 지점"]
S1=[("n","t","n","n","n"),("N4","t","n","c","n"),("n","t","n","n","n"),("n","t","n","n","n"),("U5","t","n","c","n"),("I2","t","n","n","n"),("G4","t","n","c","c")]
S2=[("n","t","n","n","n")]*7
def scen(opt):
    data=S1 if opt==1 else S2
    s=S(f"sc{opt}",1250,84+len(SC)*44+34,"새 일이 생길 때 고쳐야 하는 곳")
    cols=["새 상태 코드","MES","SAP ERP","물류 L2","제어 L2"]; X=[430+i*165 for i in range(5)]
    s.text(30,36,"생긴 일","th")
    for x,c in zip(X,cols): s.text(x,36,c,"th","middle")
    for r,(nm,row) in enumerate(zip(SC,data)):
        y=56+r*44; s.raw(f'<line class="grid" x1="30" y1="{y}" x2="1220" y2="{y}"/>',"back"); s.text(30,y+27,nm,"t")
        for x,v in zip(X,row):
            if v=="n": s.raw(f'<line class="nd" x1="{x-8}" y1="{y+22}" x2="{x+8}" y2="{y+22}"/>')
            elif v=="t": s.node(f"c{r}{x}",x-52,y+7,104,30,["표에 한 줄"],"step",code=False)
            elif v=="c": s.node(f"c{r}{x}",x-52,y+7,104,30,["확인 · 시험"],"hold",code=False)
            else: s.node(f"c{r}{x}",x-52,y+7,104,30,[f"발번 ({v})"],"warnb",code=False)
    y=56+len(SC)*44+24
    s.text(30,y,"발번한 코드 이름(N4 등)은 예시입니다. 진도 글자는 그대로라 ERP는 영향이 없습니다." if opt==1 else "새 작업은 변환 표에서 가장 가까운 옛 코드로 나갑니다. 바깥이 따로 구분해야 할 때만 인터페이스를 고칩니다.","tn")
    return s.out()

def translate():
    R=[("냉연 · 3 준비","","G1","제어 L2 · ERP(G)","여러 작업이 한 코드로"),
       ("소둔 · 3 준비","","G1","제어 L2 · ERP(G)","여러 작업이 한 코드로"),
       ("종합판정 · 1 대기","보류 2건","LD","ERP(L)","보류 여러 건 → 대표 한 건"),
       ("포장 · 4 진행","","J1","제어 L2 · ERP(J)","옛 코드가 없던 순간 → 직전 코드"),
       ("출하전검사 · 1 대기","새 작업","N1","물류 L2 · ERP(N)","새 작업 → 가장 가까운 코드")]
    s=S("tr",1250,60+len(R)*58,"2안에서 바깥으로 나가는 값을 계산하는 예")
    s.text(140,26,"안쪽 (작업 · 단계)","th","middle"); s.text(520,26,"변환 표","th","middle"); s.text(700,26,"나가는 값","th","middle"); s.text(900,26,"받는 곳 (L2는 추정)","th","middle"); s.text(1120,26,"변환의 종류","th","middle")
    for i,(a,b,c,d,k) in enumerate(R):
        y=42+i*58
        s.node(f"a{i}",30,y,220,40,[a],"step",code=False)
        if b: s.node(f"b{i}",262,y,110,40,[b],"hold" if "보류" in b else "step new",code=False)
        s.node(f"t{i}",450,y,140,40,["규칙 한 줄"],"ghost",code=False); s.node(f"c{i}",650,y,100,40,[c],"endn")
        s.arrow([(372 if b else 250,y+20),(450,y+20)]); s.link(f"t{i}",f"c{i}"); s.arrow([(750,y+20),(800,y+20)],cls="soft")
        s.text(808,y+25,d,"t"); s.text(1010,y+25,k,"tl2")
    return s.out()

HT=[("MES 화면 · 프로그램",1,"지금 코드로 조건을 겁니다",2,"조회 조건을 전부 새로 짭니다"),
("SAP ERP",0,"값도 시점도 그대로",1,"22글자 계산. 대조 필요"),
("물류 L2",0,"값도 시점도 그대로",2,"값과 시점을 똑같이 재현해야 함"),
("제어 L2",0,"값도 시점도 그대로",3,"실시간. 시험할 기회가 적음"),
("현장 교육",1,"보류 표, 새 칸",2,"새 표시 + 옛 코드 함께 표시"),
("데이터 옮기기",1,"보류만 따로 옮깁니다",2,"코일마다 작업 · 단계 · 여정을 만듭니다"),
("가동 뒤, 새 일이 생길 때마다",2,"새 코드가 바깥으로 나갑니다",1,"변환 표에 한 줄")]
LV=["없음","낮음","중간","높음"]
def heat():
    s=S("ht",1250,74+len(HT)*50,"두 안의 수정 위험 비교")
    s.text(30,34,"어디에서","th"); s.text(360,34,"1안 · 최소 변경","th"); s.text(800,34,"2안 · 획기적 변경","th")
    for i,(a,l1,n1,l2,n2) in enumerate(HT):
        y=52+i*50
        if i==len(HT)-1: s.raw(f'<line class="sep" x1="30" y1="{y-2}" x2="1220" y2="{y-2}"/>',"back")
        s.text(30,y+29,a,"tl")
        for x,l,n in ((360,l1,n1),(800,l2,n2)):
            s.raw(f'<rect class="lv lv{l}" x="{x}" y="{y+6}" width="84" height="34" rx="6"/><text class="lvt lv{l}" x="{x+42}" y="{y+28}" text-anchor="middle">{LV[l]}</text>')
            s.text(x+98,y+28,n,"t")
    return s.out()

def curve():
    s=S("cv",1250,330,"위험을 언제 지는가 (개념도)")
    x0,y0,x1,y1=90,270,1180,50
    s.raw(f'<line class="ax" x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}"/><line class="ax" x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}"/>',"back")
    s.text(x0-10,y1+6,"바깥 시스템을","tl2","end"); s.text(x0-10,y1+22,"확인 · 시험한 양","tl2","end"); s.text(x1,y0+26,"시간","tl2","end")
    gx=330; s.raw(f'<line class="sep" x1="{gx}" y1="{y1}" x2="{gx}" y2="{y0}"/>',"back"); s.text(gx,y0+26,"가동","tl","middle")
    ev=[("출하 전 재검사",520),("원자재 위탁",690),("새 판정",860),("새 대기 지점",1030)]
    for t,x in ev: s.text(x,y0+26,t,"tl2","middle"); s.raw(f'<line class="grid" x1="{x}" y1="{y1}" x2="{x}" y2="{y0}"/>',"back")
    p=[(x0,y0),(gx,y0-14)]; y=y0-14
    for t,x in ev: p+=[(x,y)]; y-=36; p+=[(x,y)]
    p+=[(x1,y)]
    s.raw('<polyline class="ln a1" points="'+" ".join(f"{a},{b}" for a,b in p)+'"/>')
    q=[(x0,y0),(gx-120,y0-20),(gx,y0-150),(gx+70,y0-160),(x1,y0-166)]
    s.raw('<polyline class="ln a2" points="'+" ".join(f"{a},{b}" for a,b in q)+'"/>')
    s.text(gx+16,y0-26,"1안: 새 코드가 생길 때마다 조금씩","tla1"); s.text(gx+90,y0-176,"2안: 가동 때 한 번, 그 뒤는 거의 없음","tla2")
    s.text(x0,318,"개념도입니다. 높이는 실제 수치가 아니라 두 안의 모양 차이를 보여줍니다.","tn")
    return s.out()

def roadmap():
    ST=[("토대","가동 전에 반드시",["쓰는 곳 조사","변환 표","보류 표 · 전이 엔진"],"영향 없음","endn"),
    ("묶음 1 · 보류","L2 · LA~LW · N3",["보류 12개를","표에서 계산"],"ERP는 L · N 한 글자","hold"),
    ("묶음 2 · 섞인 정보","A2 A4 A5 A6 B4 N2 …",["통관 · 용도 · 매출을","새 칸에서 계산"],"ERP만","attr"),
    ("묶음 3 · 출하 · 이송","P~S · U · W · T",["상차 · 이송을","작업 × 단계로"],"물류 L2","step"),
    ("묶음 4 · 공정","E~H · J",["공정을","작업 × 단계로"],"제어 L2 · 물류 L2","step")]
    s=S("rm",1250,360,"묶음별로 넘어가는 길과 두 안이 서는 자리")
    W=196; G=52
    for i,(t,sub,body,out,cls) in enumerate(ST):
        x=30+i*(W+G); s.node(f"s{i}",x,70,W,130,[t,sub,""]+body,cls)
        s.text(x+W/2,222,"바깥: "+out,"tl2","middle")
        if i:
            gx=x-G/2; s.raw(f'<polygon class="n dia" points="{gx},{116} {gx+18},{135} {gx},{154} {gx-18},{135}"/>'); s.arrow([(x-G+2,135),(gx-18,135)],head=False); s.arrow([(gx+18,135),(x,135)])
    s.text(30+W+G/2,104,"관문","tll","middle")
    s.text(625,30,"관문마다: 지난 이력을 다시 돌려 옛 코드의 값과 시점이 한 건도 어긋나지 않는지 확인합니다","tl","middle")
    def br(a,b,y,t,cls):
        xa=30+a*(W+G); xb=30+b*(W+G)+W
        s.raw(f'<polyline class="a {cls}" points="{xa},{y-10} {xa},{y} {xb},{y} {xb},{y-10}"/>',"back"); s.text((xa+xb)/2,y+20,t,"th","middle")
    br(0,1,262,"1안은 여기까지","soft"); br(0,4,312,"2안은 끝까지. 관문을 못 넘은 묶음은 1안 방식으로 남깁니다","loop")
    return s.out()

def tree():
    s=S("tre",1250,380,"조사 결과에 따라 고르는 길")
    def q(k,x,y,lines,w=300): 
        h=64; s.nodes[k]=(x,y,w,h)
        s.raw(f'<polygon class="n dia" points="{x},{y+h/2} {x+24},{y} {x+w-24},{y} {x+w},{y+h/2} {x+w-24},{y+h} {x+24},{y+h}"/>')
        for i,t in enumerate(lines): s.raw(f'<text class="t" x="{x+w/2}" y="{y+h/2-(len(lines)-1)*7+4+i*14}" text-anchor="middle">{s.esc(t)}</text>')
    q("q1",40,30,["L2가 코드 값을 보내오거나","값을 보고 설비 · 이동을 판단합니까"])
    q("q2",40,170,["그 L2를 가동 전에","고치거나 시험할 수 있습니까"])
    q("q3",470,30,["지난 이력을 다시 돌렸을 때","옛 코드가 한 건도 안 어긋납니까"])
    s.node("r1",900,24,320,76,["2안으로 갑니다","바깥은 변환 표로 그대로 유지"],"step")
    s.node("r2",900,150,320,76,["어긋난 묶음만 1안 방식으로","나머지는 2안"],"hold")
    s.node("r3",40,296,300,64,["그 L2가 쓰는 묶음은 1안","(값 그대로 저장)"],"attr")
    s.node("r4",470,170,300,64,["변환으로 재현하고","L2와 함께 시험"],"ghost",code=False)
    s.link("q1","q3"); s.text(405,54,"아니오","tl2","middle")
    s.link("q1","q2","b","t"); s.text(206,140,"예","tl2")
    s.link("q2","r3","b","t"); s.text(206,274,"아니오","tl2")
    s.link("q2","r4"); s.text(405,194,"예","tl2","middle")
    s.link("r4","q3","t","b")
    s.link("q3","r1"); s.text(835,54,"예","tl2","middle")
    s.elbow("q3","b","r2","l",[(730,124),(860,124),(860,188)],offa=110); s.text(800,116,"아니오","tl2","middle")
    return s.out()
