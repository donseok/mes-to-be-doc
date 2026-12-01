"""As-Is 문제 분석 도식. 숫자는 코드 마스터 두 개와 흐름도 캡처에서 센 것이다."""
from svgkit import S
CODES=["A1","A2","A3","A4","A5","A6","B1","B2","B3","B4","C1","C2","C3","D1","E1","F1","G1","G2","G3","H1","H2","H3","H4","I1","J1","K1",
       "L1","L2","LA","LC","LD","LE","LF","LH","LJ","LK","LL","LW","M1","N1","N2","N3","P1","Q1","R1","R2","S1","T1","T2","U1","U2","U3","U4","W1","W2","Z1"]
# 축: (이름, To-Be에서 가는 곳의 색, 해당 코드)
AXES=[("판정 유형","ent",["B1","B3","C3","H2","H4","I1","L1"]),
("품질 결과","attr",["A3","B2","H1","H3"]),
("보류","hold",["L2","LA","LC","LD","LE","LF","LH","LJ","LK","LL","LW","N3"]),
("판정 기준","hold",["LK","LL"]),
("물품형태","attr",["U3","U4"]),
("입고경로","attr",["A4","A5"]),
("통관","attr",["A2"]),
("용도","attr",["A6","B4"]),
("장소","attr",["A2","U1","U2","U3","U4","W1","W2"]),
("차량 상태","ent",["Q1","R1"]),
("매출 상태","attr",["N2"]),
("설비 위치 (입·출측)","ent",["H1","H2","H3","H4"]),
("종료 사유","attr",["Z1"])]
MIXED=set(c for _,_,cs in AXES for c in cs)
PURE=[c for c in CODES if c not in MIXED]
CW=19; LX=132
def _cols(s,y0,h):
    prev=None; x0=LX; alt=False
    for i,c in enumerate(CODES+["__"]):
        if c[0]!=prev:
            if prev is not None:
                x1=LX+i*CW
                if alt: s.raw(f'<rect class="mband" x="{x0}" y="{y0}" width="{x1-x0}" height="{h}"/>',"back")
                s.text((x0+x1)/2,y0-18,prev,"tl","middle")
                alt=not alt; x0=x1
            prev=c[0]
    for i,c in enumerate(CODES): s.raw(f'<text class="mc" x="{LX+i*CW+CW/2}" y="{y0-4}" text-anchor="middle">{c[1]}</text>',"top")
def axis_matrix():
    RH=24; y0=58; n=len(AXES)+1
    s=S("mx",1250,y0+n*RH+16,"작업진행상태 56개가 담고 있는 정보의 종류")
    _cols(s,y0,n*RH)
    s.text(LX+56*CW+26,y0-18,"코드 수","tl2","middle")
    def row(r,name,cls,codes):
        y=y0+r*RH
        s.text(LX-10,y+16,name,"tl" if r==0 else "t","end")
        s.raw(f'<line class="grid" x1="{LX}" y1="{y+RH}" x2="{LX+56*CW}" y2="{y+RH}"/>',"back")
        for c in codes:
            i=CODES.index(c); s.raw(f'<rect class="n {cls}" x="{LX+i*CW+2.5}" y="{y+4}" width="{CW-5}" height="{RH-8}" rx="3"/>')
        s.text(LX+56*CW+26,y+16,str(len(codes)),"tc","middle")
    row(0,"진행 단계만 담음","step",PURE)
    for r,(nm,cls,cs) in enumerate(AXES): row(r+1,nm,cls,cs)
    return s.out()

def deadends(answers=True):
    ROWS=[(["A3","B3","C3"],"불량·반품판정 원자재는 그 뒤 어디로 가나?","QC10(반품) → CL90 공급사 반품, 또는 ST10 재사용"),
    (["A6","B4"],"판매용 원자재는 어느 출하 흐름을 타나?","ST10 + 용도 = 원자재판매 → SH10 이후 출하 흐름"),
    (["L2","LA~LW (10개)"],"보류가 풀리면 어디로 가나?","보류는 행으로 끝나고 스텝은 QC10 그대로. 0건이면 ST10"),
    (["M1"],"충당되면 어디로 가나?","ST10 → 출하 충당 → SH10"),
    (["U3","U4"],"위탁처에서 돌아온 코일은 어디로 들어오나?","TR30 → PR20(다음 공정) 또는 ST10"),
    (["T2"],"반납을 인수한 뒤에는?","RT20 → QC10(반품)"),
    (["W2"],"물류기지에서 출하되면 어디로 이어지나?","SH10(위치 = 물류기지) → SH20 이후"),
    (["U1","T1","W1"],"들어오는 화살표가 없다. 어느 상태에서 넘어오나?","PR20 · ST10 · SH50에서 갈라진다 (갈래 도식)"),
    (["I1"],"마스터에는 있는데 흐름도에 없다. 언제 쓰나?","QC10(반품)으로 통합. 사용 여부 확인 필요")]
    s=S("de" if answers else "de2",1250 if answers else 860,40+len(ROWS)*58+10,"흐름도에서 출구나 입구가 없는 상태")
    s.text(20,22,"흐름도의 상태","tl"); s.text(470,22,"그림에 답이 없는 질문","tl")
    if answers: s.text(880,22,"To-Be의 답","tl")
    for r,(cs,q,a) in enumerate(ROWS):
        y=36+r*58; x=20
        for j,c in enumerate(cs):
            w=128 if "~" in c else 58
            cls="lraw" if c[0] in "ABC" else "lwht"
            s.node(f"c{r}{j}",x,y,w,40,[c],cls); x+=w+8
        s.node(f"q{r}",470,y,350,40,[q],"warnb",code=False)
        s.arrow([(x,y+20),(470,y+20)],cls="loop dash")
        if answers:
            s.node(f"a{r}",880,y,350,40,[a],"step",code=False); s.arrow([(820,y+20),(880,y+20)])
    return s.out()

PRGN={"A":6,"B":4,"C":3,"D":1,"E":1,"F":1,"G":3,"H":4,"I":1,"J":1,"K":1,"L":12,"M":1,"N":3,"P":1,"Q":1,"R":2,"S":1,"T":2,"U":4,"W":2,"Z":1}
def hier():
    s=S("hi",620,330,"진도코드 하나에 달린 작업진행상태 개수")
    x0=34; bw=20; pitch=26; base=270; k=15.5
    for v in (0,4,8,12):
        y=base-v*k; s.raw(f'<line class="grid" x1="{x0-6}" y1="{y}" x2="{x0+22*pitch}" y2="{y}"/>',"back"); s.text(x0-10,y+4,str(v),"tl2","end")
    for i,(p,n) in enumerate(PRGN.items()):
        x=x0+i*pitch; h=n*k
        cls="ghostf" if n==1 else ("warnb" if p=="L" else "lraw")
        s.raw(f'<rect class="n {cls}" x="{x}" y="{base-h}" width="{bw}" height="{h}" rx="3"/>')
        s.text(x+bw/2,base+16,p,"tc","middle"); s.text(x+bw/2,base-h-5,str(n),"tl2","middle")
    s.text(34,24,"하위 코드가 1개뿐인 진도 11개 (회색): 두 단계로 나눌 이유가 없다","tn")
    s.text(34,42,"L 하나에 12개 (전체의 21%): 대기 지점 하나에 보류 사유가 몰려 있다","twarn")
    s.text(34,318,"E · F · G · H 네 진도의 9개 코드가 모든 공정을 함께 쓴다. 공정이 몇 개든 '작업 중'은 G2 하나다.","tn")
    return s.out()
KINDS=[("할 일을 기다림","대상 17 · 대기 14 · 예정 3",34,"lraw"),("결과 값","불합격 6 · 불량 2 · 판매용 1",9,"warnb"),("끝나지 않은 사유","미입력 2 · 미채취 1 · 보류 2",5,"hold"),
       ("일어난 일","출고완료 · 보관매출 발생 · 출하완료",3,"ent"),("놓인 상태","재고 · 가입고 · 선상통관",3,"attr"),("진행 중","작업 중 · 시험중",2,"step")]
def naming():
    s=S("nm",620,330,"작업진행상태 이름 56개가 말하는 것의 종류")
    x0=150; k=8.6
    for i,(nm,ex,n,cls) in enumerate(KINDS):
        y=34+i*46
        s.text(x0-10,y+17,nm,"tl","end")
        s.raw(f'<rect class="n {cls}" x="{x0}" y="{y}" width="{n*k:.0f}" height="26" rx="4"/>')
        s.text(x0+n*k+8,y+17,str(n),"tc"); s.text(x0+n*k+34,y+17,ex,"tl2")
    s.text(20,318,"'상태' 한 칸에 여섯 종류의 말이 섞여 있다. 대상과 대기를 가르는 기준도 마스터에 없다.","tn")
    return s.out()

WKCAT=[("SZ0000 공통",set(CODES),{}),("SA0001 공통",{"E1","F1","G1","G2","G3","H1","H2","H3","H4","J1"},{}),
("SO0000 외주공정",{"E1","H2","U1","U2","U4"},{"E1"}),("SZ6001 출하",{"P1","Q1","R1","R2","S1","T1","T2","U1","U2","U3","U4","W1","W2","Z1"},{"Z1"})]
def catmatrix():
    RH=26; y0=58
    s=S("cm",1250,y0+4*RH+140,"작업진행상태와 진도코드의 카테고리별 행 복사")
    _cols(s,y0,4*RH)
    s.text(LX+56*CW+26,y0-18,"행 수","tl2","middle")
    for r,(nm,cs,diff) in enumerate(WKCAT):
        y=y0+r*RH; s.text(LX-10,y+17,nm,"t","end")
        s.raw(f'<line class="grid" x1="{LX}" y1="{y+RH}" x2="{LX+56*CW}" y2="{y+RH}"/>',"back")
        for c in cs:
            i=CODES.index(c); s.raw(f'<rect class="n {"pmf" if c in diff else "lraw"}" x="{LX+i*CW+2.5}" y="{y+5}" width="{CW-5}" height="{RH-10}" rx="3"/>')
        s.text(LX+56*CW+26,y+17,str(len(cs)),"tc","middle")
    # PRG grid
    y1=y0+4*RH+52; P="ABCDEFGHIJKLMNPQRSTUWZ"; PW=26
    s.text(20,y1-22,"진도코드 (22개 × 카테고리 3개)","tl")
    for i,ch in enumerate(P): s.raw(f'<text class="mc" x="{LX+i*PW+PW/2}" y="{y1-4}" text-anchor="middle">{ch}</text>',"top")
    PC=[("SZ0000 공통",set(P),{}),("SJ0001 제품종합결과",set("LMNPQRSTZ"),{"L","Z"}),("SA0001 공통",set("EFGHJ"),{})]
    for r,(nm,cs,diff) in enumerate(PC):
        y=y1+r*RH; s.text(LX-10,y+17,nm,"t","end")
        s.raw(f'<line class="grid" x1="{LX}" y1="{y+RH}" x2="{LX+22*PW}" y2="{y+RH}"/>',"back")
        for c in cs:
            i=P.index(c); s.raw(f'<rect class="n {"pmf" if c in diff else "lraw"}" x="{LX+i*PW+3}" y="{y+5}" width="{PW-6}" height="{RH-10}" rx="3"/>')
        s.text(LX+22*PW+22,y+17,str(len(cs)),"tc","middle")
    return s.out()

def holdmap():
    ST=[("A","입고대기"),("B","외관판정"),("C","충당대기"),("D","작업대기"),("E","지시대기"),("F","작업대기"),("G","작업중"),("H","부적합"),("J","포장"),("K","입고대기"),("L","종합판정"),("M","충당대기"),("N","출하지시"),("P","상차편성"),("Q","배차"),("R","상차"),("S","출문"),("Z","완료")]
    s=S("hm",1250,360,"보류를 걸 수 있는 자리는 L과 N 두 곳뿐이다")
    x0=24; w=58; p=67; y=120
    X={}
    for i,(c,n) in enumerate(ST):
        x=x0+i*p; X[c]=x
        cls="hold" if c in "LN" else ("lraw" if c in "ABCD" else ("lpnk" if c in "EFGHJ" else "lwht"))
        s.node("s"+c,x,y,w,46,[c,n],cls)
        if i: s.arrow([(x-9,y+23),(x,y+23)])
    def up(c,t1,t2):
        cx=X[c]+w/2; s.arrow([(cx,62),(cx,y)],cls="soft"); s.text(cx,36,t1,"tl","middle"); s.text(cx,52,t2,"tl2","middle")
    up("L","품질 보류","L2 · LA~LW (11개)"); up("N","출하 보류","N3 (1개)")
    def br(a,b,row,t,cls="twarn"):
        xa=X[a]; xb=X[b]+w; yy=y+70+row*44
        s.raw(f'<polyline class="a loop" points="{xa},{y+52} {xa},{yy} {xb},{yy} {xb},{y+52}"/>',"back")
        s.text((xa+xb)/2,yy+16,t,cls,"middle")
    br("A","C",0,"원자재 성분 문제는 여기서 생긴다")
    br("E","J",0,"공정 대기·작업 중 보류: 코드 없음 (부적합 H만)")
    br("P","S",0,"출하지시 뒤의 품질·출하 보류: 코드 없음")
    s.raw(f'<path class="a loop dash" d="M{X["A"]+w/2+40},{y+70+24} C{X["A"]+200},{y+190} {X["L"]-140},{y+190} {X["L"]+w/2},{y+52}" marker-end="url(#ahl-hm)"/>',"back")
    s.text((X["C"]+X["L"])/2+40,y+200,"원자재성분 미입력·불합격(LA · LC)은 제품이 다 만들어진 뒤 종합판정에서야 보류로 드러난다","twarn","middle")
    s.text(24,348,"보류가 상태 값이라서, 보류를 걸면 원래 있던 자리(진도)가 지워진다. 풀린 뒤 어디로 돌아갈지는 코드에 없다.","tn")
    return s.out()

def causes():
    Cs=[("c1","한 칸에 모든 정보를 넣는다",["코드 하나 = 단계 + 속성","+ 보류 + 결과"]),("c2","코드값에 순서와 계층을 담는다",["알파벳 = 업무 순서","첫 글자 = 진도"]),
        ("c3","규칙이 마스터 밖에 있다",["전이 · 정의 · 이력이","코드 마스터에 없다"]),("c4","카테고리마다 행을 복사한다",["같은 코드를 화면·영역별로","다시 입력"])]
    Ss=[("s1","진행 단계만 담은 코드는 56개 중 18개",["c1"]),("s2","보류는 한 번에 하나만 저장된다",["c1"]),("s3","보류를 걸 수 있는 자리가 L과 N뿐",["c1"]),
        ("s4","남은 글자 3개, I는 순서 밖",["c2"]),("s5","진도 11개는 하위 코드가 1개, L은 12개",["c2"]),
        ("s6","출구 없는 코드 21개, 갈래 3개는 미연결",["c3"]),("s7","1:1인 진도·작업진행상태 11쌍 중 이름 일치 3쌍",["c3"]),
        ("s8","복사 행 43개 중 4개는 이름이 달라졌다",["c4"]),("s9","순차가 채워진 것은 56개 중 1개",["c4","c2"])]
    Is=[("i1","새 프로세스마다 코드 발번 + 프로그램 수정",["s1","s4","s6"]),("i2","품질 보류가 가려지거나 늦게 드러난다",["s2","s3"]),
        ("i3","화면 · 리포트 집계가 어긋난다",["s1","s5","s7","s8","s9"]),("i4","재고 · 매출과 상태가 따로 논다",["s1","s2"]),("i5","이행 · 인터페이스 위험",["s6","s7","s8"])]
    s=S("cz",1250,560,"네 가지 원인이 증상과 업무 영향으로 이어지는 길")
    s.text(160,22,"원인 (구조)","tl","middle"); s.text(620,22,"증상 (마스터와 흐름도에서 센 것)","tl","middle"); s.text(1085,22,"업무 영향","tl","middle")
    for i,(k,t,sub) in enumerate(Cs): s.node(k,20,60+i*122,280,76,[t]+sub,"warnb",code=True)
    for i,(k,t,_) in enumerate(Ss): s.node(k,440,40+i*56,360,42,[t],"lwht",code=False)
    for i,(k,t,_) in enumerate(Is): s.node(k,940,62+i*98,290,56,[t],"endn",code=False)
    def curve(a,b,cls):
        x1,y1=s.P(a,"r"); x2,y2=s.P(b,"l"); m=(x1+x2)/2
        s.raw(f'<path class="a {cls}" d="M{x1},{y1} C{m},{y1} {m},{y2} {x2},{y2}"/>',"back")
    for k,_,src in Ss:
        for c in src: curve(c,k,"loop")
    for k,_,src in Is:
        for c in src: curve(c,k,"soft")
    return s.out()
if __name__=="__main__":
    print(len(PURE),PURE); print(sum(PRGN.values()), sum(n for *_,n,_ in KINDS))
