"""세 안(1안 최소 변경, 2안 획기적 변경, 3안 화면 우선 변경) 비교용 도식."""
from svgkit import S
from diagrams_decision import _pie, SC

def contract3():
    s=S("ct3",1250,470,"세 안 모두 바깥과의 약속은 그대로 둔다")
    s.text(170,26,"MES 안쪽에 저장하는 것","th","middle"); s.text(520,26,"바깥 값을 만드는 곳","th","middle"); s.text(800,26,"바깥과의 약속","th","middle"); s.text(1090,26,"다른 시스템","th","middle")
    L=[("1안 · 최소 변경",["작업진행상태 그대로 저장","+ 보류 표 · 코일 정보 칸"],"attr",["저장 값 그대로","보류 12개 · 진도 글자만 계산"]),
       ("3안 · 화면 우선 변경",["작업진행상태 그대로 저장","+ 화면용 작업 · 단계 칸","+ 보류 표 · 코일 정보 칸"],"o3",["저장 값 그대로","보류 12개 · 진도 글자만 계산"]),
       ("2안 · 획기적 변경",["새 방식으로 저장: 작업 × 단계","+ 보류 표 · 코일 정보 칸"],"step",["56개 전부 계산","작업 · 단계 · 보류 → 옛 코드"])]
    for i,(t,sub,cls,tr) in enumerate(L):
        y=52+i*132
        s.node(f"i{i}",30,y,280,104,[t]+sub,cls); s.node(f"t{i}",410,y+17,220,70,tr,"ghost",code=False)
        s.link(f"i{i}",f"t{i}"); s.arrow([(630,y+52),(710,y+52)])
    s.node("c",710,52,180,368,["진도코드","작업진행상태","","값 그대로","바뀌는 시점 그대로"],"endn")
    for i,(t,sub) in enumerate([("SAP ERP","진도 한 글자"),("물류 L2","이동 대상 판단 (추정)"),("제어 L2","라인 작업 (추정)")]):
        s.node(f"e{i}",980,52+i*132,230,104,[t,sub],"lwht"); s.arrow([(890,236),(935,236),(935,104+i*132),(980,104+i*132)])
    s.text(625,454,"1안과 3안은 작업진행상태를 저장한 값 그대로 보내고 보류 코드 12개만 계산합니다. 2안은 56개를 모두 계산합니다. 진도 글자는 세 안 모두 그 첫 글자입니다.","tn","middle")
    return s.out()

def three_way():
    s=S("tw",1250,400,"세 안은 무엇을 저장하고 무엇을 보여 주는가")
    P=[("1안 · 최소 변경","attr","작업진행상태 56개","옛 코드","화면도 바깥도 옛 코드",False,False),
       ("3안 · 화면 우선 변경","o3","작업진행상태 + 작업 · 단계 칸","작업 × 단계","저장과 바깥은 옛 코드, 화면만 새로",False,False),
       ("2안 · 획기적 변경","step","작업 × 단계 · 여정","작업 × 단계","저장도 화면도 새로, 바깥은 계산",True,False)]
    for i,(t,cls,st,scr,cap,calc_out,_) in enumerate(P):
        x=30+i*410
        s.raw(f'<rect class="n ghost" x="{x}" y="14" width="380" height="350" rx="12"/>',"back")
        s.text(x+190,44,t,"th","middle")
        s.node(f"scr{i}",x+90,66,200,56,["사람이 보는 화면",scr],"step" if scr!="옛 코드" else "lwht")
        s.node(f"st{i}",x+60,166,260,64,["저장하는 것",st],cls)
        s.node(f"out{i}",x+90,274,200,56,["바깥 시스템","옛 코드"],"endn")
        s.arrow([(x+190,166),(x+190,122)])
        s.arrow([(x+190,230),(x+190,274)],cls="loop dash" if calc_out else "")
        s.text(x+200,256,"계산해서 보냅니다" if calc_out else "저장 값 그대로 · 진도는 계산","tll" if calc_out else "tl2")
        s.text(x+200,148,"그대로 보여 줍니다","tl2")
        s.text(x+190,352,cap,"tl","middle")
    return s.out()

def faces():
    s=S("fc",1250,400,"3안: 코일 한 개의 두 얼굴")
    s.node("ev",505,24,240,52,["현장에서 생긴 일","포장을 시작했습니다"],"lwht")
    s.node("en",505,120,240,70,["전이 엔진","한 번에 두 칸을 함께 적습니다"],"endn")
    s.link("ev","en","b","t")
    s.text(250,112,"바깥 얼굴 · 옛 코드 그대로","th","middle"); s.text(1000,112,"안쪽 얼굴 · 사람이 보는 표시","th","middle")
    s.node("old",150,236,200,70,["작업진행상태","J1 (포장작업 대상)"],"lwht"); s.node("new",900,236,200,70,["작업 · 단계","포장 · 4 진행"],"step")
    s.elbow("en","l","old","t",[(250,155)]); s.elbow("en","r","new","t",[(1000,155)])
    s.node("pair",505,244,240,54,["짝 검사: 두 칸이 맞는지 확인","어긋나면 경고합니다 (원본은 옛 코드)"],"ghost",code=False)
    s.arrow([(350,271),(505,271)],cls="soft dash",both=True); s.arrow([(745,271),(900,271)],cls="soft dash",both=True)
    for i,(t,v) in enumerate([("SAP ERP","J"),("제어 L2 (추정)","J1")]):
        s.node(f"x{i}",40+i*230,340,190,46,[t,v],"endn"); s.arrow([(250,306),(135+i*230,340)])
    s.node("scr",780,340,440,46,["화면: 포장 · 4 진행 ●●●●○ · 작업 14개 중 9번째 · 보류 1건   (옛 코드 J1)"],"step",code=False)
    s.arrow([(1000,306),(1000,340)])
    s.text(240,226,"J1은 저장 값 그대로, ERP에는 첫 글자","tl2","end"); s.text(1010,226,"지금은 코드가 없는 '포장 중'도 보입니다","tl2")
    return s.out()

def opt3_timeline():
    s=S("o3t",1250,250,"3안에서 출하 전 재검사를 넣었을 때 바깥과 화면")
    s.text(30,66,"바깥에 나가는 코드","th"); s.text(30,84,"바뀌는 순서가 지금과 같습니다","tl2")
    s.text(30,176,"사람이 보는 화면","th"); s.text(30,194,"새 작업이 끼어듭니다","tl2")
    X=[250,480,710,940]
    s.node("o1",X[0],44,660,44,["N1 (출하지시대기)"],"endn"); s.node("o2",X[3],44,200,44,["P1 (상차편성대기)"],"endn")
    s.arrow([(910,66),(940,66)])
    for i,(t,cls) in enumerate([("출하지시 · 1 대기","step"),("출하전검사 · 1 대기","step new"),("출하전검사 · 4 진행","step new"),("상차 · 1 대기","step")]):
        s.node(f"n{i}",X[i],154,200,44,[t],cls,code=False)
        if i: s.arrow([(X[i-1]+200,176),(X[i],176)])
    for i in (1,2): s.arrow([(X[i]+100,154),(X[i]+100,88)],cls="soft dash")
    s.text(826,126,"새로 생긴 작업은 가장 가까운 옛 코드(N1)로 나갑니다","tll")
    s.text(30,236,"N1에서 P1로 넘어가는 조건이 달라집니다. 바깥은 검사 중인 코일도 N1(출하지시대기)로 봅니다(2안도 같습니다).","tn")
    return s.out()

HV3=[("1 섞인 정보",.5,"섞인 채 멈춤. 진짜 값은 코일 정보 칸",.5,"저장 코드는 섞인 채. 맞출 곳 셋",1,"물음마다 자리가 따로"),
("2 코드 발번",.5,"새 대기 지점은 발번",.75,"발번 없음. 가장 가까운 옛 코드를 고름",1,"발번 없음"),
("3 가려지는 보류",1,"여러 건. 옛 보류는 지금 자리",1,"여러 건. 옛 보류는 지금 자리",1,"여러 건. 새 보류는 자리 지정"),
("4 프로그램 속 흐름",.75,"다음 갈 곳이 표에. 공정 고리는 남음",.75,"여정은 예상 경로. 공정 고리는 남음",1,"여정에 다음 일이 적힘"),
("5 화면마다 다른 말",.75,"뜻은 한 곳. 56개는 계속 외움",.75,"현장은 새 말, 전산은 옛 코드",1,"다섯 단계만 알면 됨")]
COLX=[300,610,920]; COLN=["1안 · 최소 변경","3안 · 화면 우선 변경","2안 · 획기적 변경"]; COLC=["a","c","b"]
def harvey3(only=None):
    s=S("hv3"+str(only or ""),1250,70+len(HV3)*56,"문제 다섯 가지가 풀리는 정도")
    s.text(30,30,"문제","th")
    cols=[0,1,2] if only is None else [only]
    for j,k in enumerate(cols): s.text((COLX[j] if only is None else 330),30,COLN[k],"th")
    for i,row in enumerate(HV3):
        y=50+i*56; s.raw(f'<line class="grid" x1="30" y1="{y}" x2="1220" y2="{y}"/>',"back"); s.text(30,y+33,row[0],"tl")
        for j,k in enumerate(cols):
            x=(COLX[j] if only is None else 330); f=row[1+2*k]; n=row[2+2*k]
            s.raw(_pie(x+18,y+28,15,f,COLC[k])); s.text(x+44,y+33,n,"t")
    return s.out()

HT3=[("MES 화면 · 프로그램",1,"옛 코드로 조건",2,"화면 새로 + 세 곳 맞추기",2,"조회 조건 전부 새로"),
("SAP ERP",0,"첫 글자 계산 (조건: 24쪽)",0,"첫 글자 계산 (조건: 24쪽)",1,"56개에서 계산, 대조"),
("물류 L2",0,"저장 값 그대로 (N3은 계산)",0,"저장 값 그대로 (N3은 계산)",2,"값과 시점을 재현"),
("제어 L2",0,"저장 값 그대로",0,"저장 값 그대로",3,"실시간, 시험 기회 적음"),
("현장 교육",1,"보류 표, 코일 정보 칸",2,"새 표시 + 옛 코드 함께",2,"새 표시 + 옛 코드 함께"),
("데이터 옮기기",1,"보류만 따로",2,"코일마다 칸 · 여정 생성",2,"코일마다 칸 · 여정 생성"),
("가동 뒤, 새 일이 생길 때",2,"새 코드가 바깥으로",1,"주로 MES 안에서 확인",1,"변환 표에 한 줄")]
LV=["없음","낮음","중간","높음"]
def heat3():
    s=S("ht3",1250,74+len(HT3)*50,"세 안의 수정 위험 비교")
    s.text(30,34,"어디에서","th")
    for x,n in zip(COLX,COLN): s.text(x,34,n,"th")
    for i,row in enumerate(HT3):
        y=52+i*50
        if i==len(HT3)-1: s.raw(f'<line class="sep" x1="30" y1="{y-2}" x2="1220" y2="{y-2}"/>',"back")
        if 1<=i<=3: s.raw(f'<rect class="mband" x="20" y="{y}" width="1210" height="50"/>',"back")
        s.text(30,y+29,row[0],"tl")
        for j,x in enumerate(COLX):
            l=row[1+2*j]; n=row[2+2*j]
            s.raw(f'<rect class="lv lv{l}" x="{x}" y="{y+8}" width="70" height="32" rx="6"/><text class="lvt lv{l}" x="{x+35}" y="{y+29}" text-anchor="middle">{LV[l]}</text>')
            s.text(x+80,y+29,n,"t")
    return s.out()

SCD={1:[("n","t","n","n","n"),("N4","c","n","c","n"),("n","t","n","n","n"),("n","t","n","n","n"),("U5","c","n","c","n"),("I2","c","n","n","n"),("G4","c","n","c","c")],
     2:[("n","t","n","n","n"),("n","c","n","n","n"),("n","t","n","n","n"),("n","t","n","n","n"),("n","c","n","c","n"),("n","c","n","n","n"),("n","c","n","n","n")],
     3:[("n","t","n","n","n"),("n","c","n","n","n"),("n","t","n","n","n"),("n","t","n","n","n"),("n","c","n","c","n"),("n","c","n","n","n"),("n","c","n","n","n")]}
NOTE={1:"발번한 코드 이름(N4 등)은 예시입니다. ERP가 받는 진도 글자는 그대로입니다. L2 칸은 7쪽의 짐작을 따랐습니다.",
      2:"새 작업은 가장 가까운 옛 코드로 나갑니다. 새 일의 실적 입력은 MES에 만듭니다. 원자재가 위탁 코드(U 계열)를 타는 것은 물류 L2에 확인합니다.",
      3:"옛 코드가 넘어가는 조건을 고치는 일은 MES 안에서 확인 · 시험합니다. 원자재가 위탁 코드(U 계열)를 타는 것은 물류 L2에 확인합니다."}
def scen3(opt):
    data=SCD[opt]
    s=S(f"s3{opt}",1250,84+len(SC)*44+34,"새 일이 생길 때 고쳐야 하는 곳")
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
    s.text(30,56+len(SC)*44+24,NOTE[opt],"tn")
    return s.out()

def curve3():
    s=S("cv3",1250,340,"위험을 언제 지는가 (개념도)")
    x0,y0,x1,y1=90,270,1180,50
    s.raw(f'<line class="ax" x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}"/><line class="ax" x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}"/>',"back")
    s.text(x0-10,y1+6,"바깥 시스템을","tl2","end"); s.text(x0-10,y1+22,"확인 · 시험한 양","tl2","end"); s.text(x1,y0+26,"시간","tl2","end")
    gx=330; s.raw(f'<line class="sep" x1="{gx}" y1="{y1}" x2="{gx}" y2="{y0}"/>',"back"); s.text(gx,y0+26,"가동","tl","middle")
    ev=[("출하 전 재검사",520,1,0),("원자재 위탁",690,1,1),("새 판정",860,0,0),("새 대기 지점",1030,1,0)]
    for t,x,_,_ in ev: s.text(x,y0+26,t,"tl2","middle"); s.raw(f'<line class="grid" x1="{x}" y1="{y1}" x2="{x}" y2="{y0}"/>',"back")
    def line(start,h1,h3,cls):
        p=[(x0,y0),(gx,start)]; y=start
        for t,x,a,b in ev:
            d=(a*h1)+(b*h3) if cls=="a1" else (b*h3)
            if d: p+=[(x,y)]; y-=d; p+=[(x,y)]
        p+=[(x1,y)]; s.raw('<polyline class="ln '+cls+'" points="'+" ".join(f"{a},{b}" for a,b in p)+'"/>'); return y
    line(y0-14,40,0,"a1"); s.text(x1-4,y0-144,"1안: 새 코드가 생길 때마다","tla1","end")
    line(y0-19,0,16,"a3"); s.text(x1-4,y0-46,"3안: 가동 때도, 그 뒤에도 낮음","tla3","end")
    q=[(x0,y0),(gx-120,y0-20),(gx,y0-150),(gx+70,y0-160),(690,y0-160),(690,y0-176),(x1,y0-176)]
    s.raw('<polyline class="ln a2" points="'+" ".join(f"{a},{b}" for a,b in q)+'"/>'); s.text(gx+90,y0-170,"2안: 가동 때 한 번 크게","tla2")
    s.text(x0,326,"개념도입니다. 높이는 실제 수치가 아니라 세 안의 모양 차이를 보여줍니다. 3안은 그 대신 MES 안쪽의 일이 큽니다(20쪽).","tn")
    return s.out()

def switch():
    B=["토대","묶음 1 · 보류","묶음 2 · 입고 · 판정","묶음 3 · 출하 · 이송","묶음 4 · 공정"]
    OUT=["","ERP는 L · N 한 글자","ERP만","물류 L2 (추정)","제어 · 물류 L2 (추정)"]
    s=S("sw",1250,420,"묶음마다 화면과 원본이 무엇인가")
    X=[250+i*196 for i in range(5)]
    for i,(b,o) in enumerate(zip(B,OUT)):
        s.text(X[i]+88,28,b,"th","middle")
        if o: s.text(X[i]+88,46,"바깥: "+o,"tl2","middle")
    ROWS=[("1안 · 최소 변경",["옛","옛","옛","옛"],["표","옛","옛","옛"]),
          ("3안 · 화면 우선 변경",["새","새","새","새"],["표","옛","옛","옛"]),
          ("2안 · 획기적 변경",["새","새","새","새"],["표","새","새","새"])]
    LAB={"옛":("옛 코드","lwht"),"새":("작업 × 단계","step"),"표":("보류 표","hold")}
    for r,(nm,scr,src) in enumerate(ROWS):
        y=74+r*116
        s.text(30,y+8,nm,"th"); s.text(30,y+38,"화면","tl2"); s.text(30,y+78,"원본 (기준 값)","tl2")
        if r<2: s.raw(f'<line class="grid" x1="30" y1="{y+102}" x2="1220" y2="{y+102}"/>',"back")
        s.node(f"f{r}",X[0],y+16,176,74,(["조사 · 변환 표","보류 표 · 전이 엔진"] if r==2 else ["조사","보류 표 · 전이 엔진"]),"endn",code=False)
        for i in range(4):
            t,c=LAB[scr[i]]; s.node(f"a{r}{i}",X[i+1],y+16,176,34,[t],c,code=False)
            t,c=LAB[src[i]]; s.node(f"b{r}{i}",X[i+1],y+56,176,34,[t],c,code=False)
    return s.out()

def tree3():
    s=S("tr3",1250,400,"조사 결과에 따라 고르는 길")
    def q(k,x,y,lines,w=310):
        h=64; s.nodes[k]=(x,y,w,h)
        s.raw(f'<polygon class="n dia" points="{x},{y+h/2} {x+24},{y} {x+w-24},{y} {x+w},{y+h/2} {x+w-24},{y+h} {x+24},{y+h}"/>')
        for i,t in enumerate(lines): s.raw(f'<text class="t" x="{x+w/2}" y="{y+h/2-(len(lines)-1)*7+4+i*14}" text-anchor="middle">{s.esc(t)}</text>')
    q("q1",40,30,["가동 전에 L2 조사를 마치고","L2와 함께 시험할 수 있습니까"])
    q("q2",470,30,["지난 이력과 대조했을 때","설명되지 않는 불일치가 0건입니까"])
    q("q3",40,180,["현장 화면을","이번 가동에 바꾸려 합니까"])
    s.node("r2",900,24,320,76,["2안으로 갑니다","바깥은 변환 표로 그대로 유지"],"step")
    s.node("r3",460,174,330,76,["3안으로 가동합니다","어긋난 묶음은 옛 코드를 원본으로"],"o3")
    s.node("r1",40,310,310,64,["1안으로 갑니다","작업진행상태도 화면도 지금 그대로"],"attr")
    s.node("r3b",900,174,320,76,["가동 뒤, 대조를 통과한 묶음부터","원본을 바꿔 2안으로"],"ghost",code=False)
    s.link("q1","q2"); s.text(410,54,"예","tl2","middle")
    s.link("q1","q3","b","t"); s.text(206,150,"아니오","tl2")
    s.link("q2","r2"); s.text(840,54,"예","tl2","middle")
    s.link("q2","r3","b","t"); s.text(640,150,"아니오","tl2")
    s.link("q3","r3"); s.text(410,204,"예","tl2","middle")
    s.link("q3","r1","b","t"); s.text(206,290,"아니오","tl2")
    s.link("r3","r3b",cls="soft dash")
    return s.out()
