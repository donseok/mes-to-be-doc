from svgkit import S
W=104; H=56; PT=132

def asis():
    s=S("asis",1250,1150,"현행 작업진행상태 흐름과 문제 지점 11곳")
    # ---- row A
    y=74
    s.band(36,40,446,330,"A 입고대기","grp"); s.band(470+24,40,250,330,"B 판정대기","grp"); s.band(756,40,170,330,"C 충당대기","grp")
    s.dot("s0",22,y+28)
    s.node("A1",50,y,W,H,["A1","입고예정"],"lraw"); s.node("A2",182,y,W,H,["A2","선상통관"],"lraw")
    for i,(k,nm) in enumerate([("A4",["입고예정","(CR-PLAN)"]),("A5",["입고예정","(외주가공)"]),("A3",["불량"]),("A6",["판매대기"])]):
        s.node(k,314,y+i*68,W,H,[k]+nm,"lgrn")
    s.dot("g1",452,y+28)
    s.node("B1",510,y,W,H,["B1","원자재 외관","판정 대상"],"lraw")
    s.dot("g2",690,y+28)
    for i,(k,nm) in enumerate([("B2","불량"),("B3","반품판정대상"),("B4","판매용")]):
        s.node(k,638-12,y+(i+1)*68,W,H,[k,nm],"lraw")
    s.node("C1",790-22,y,W,H,["C1","가입고"],"lraw"); s.node("C2",768,y+68,W,H,["C2","재고"],"lraw"); s.node("C3",768,y+136,W,H,["C3","반품판정대상"],"lraw")
    s.dot("g3",900,y+28)
    s.node("D1",960,y,W,H,["D1","불출대상"],"lgrn")
    s.link("s0","A1"); s.link("A1","A2")
    tx=300
    for k in ("A4","A5","A3","A6"):
        py=s.P(k,"l")[1]; s.arrow([(286,y+28),(tx,y+28),(tx,py),(314,py)] if k!="A4" else [(286,y+28),(314,y+28)])
    s.link("A4","g1"); s.elbow("A5","r","g1","b",[(452,y+68+28)])
    s.link("g1","B1"); s.link("B1","g2")
    tb=620-6
    for k in ("B2","B3","B4"):
        py=s.P(k,"l")[1]; s.arrow([(tb,y+28),(tb,py),(626,py)])
    s.link("B2","g2","t","b",offa=12)
    s.link("B2","B3","b","t",offa=-20,offb=-20)
    s.arrow([s.P("B2","r"),(744,s.P("B2","r")[1]),(744,s.P("B4","r")[1]),s.P("B4","r")])
    s.link("g2","C1")
    s.arrow([(752,y+28),(752,s.P("C2","l")[1]),s.P("C2","l")])
    s.link("C1","C2","b","t"); s.link("C2","C3","b","t")
    s.elbow("C2","r","g3","b",[(900,s.P("C2","r")[1])])
    s.link("g3","D1")
    # ---- row B
    yb=470
    xs=[50,182,314,446]
    s.node("E1",50,yb,W,H,["E1","스케쥴편성","대상"],"lpnk"); s.node("F1",182,yb,W,H,["F1","보급대상"],"lpnk")
    s.node("G1",314,yb,W,H,["G1","투입대상"],"lpnk"); s.node("G2a",446,yb,W,H,["G2","작업 중"],"lpnk")
    s.dot("ge",582,yb+28,bold=True); s.dot("gs",630,yb+28)
    s.node("G2b",672,yb,W,H,["G2","작업 중"],"lpnk"); s.node("G3",804,yb,W,H,["G3","출측분기","대상"],"lpnk"); s.node("J1",936,yb,W,H,["J1","포장작업","대상"],"lpnk")
    s.node("H1",314,yb+72,W,H,["H1","부적합","입측인출 대상"],"lpnk"); s.node("H2",314,yb+144,W,H,["H2","입측 부적합","판정 대상"],"lpnk")
    s.dot("hs",452,yb+100)
    s.node("H3",672,yb+72,W,H,["H3","부적합","출측분기 대상"],"lpnk"); s.node("H4",672,yb+144,W,H,["H4","출측 부적합","판정 대상"],"lpnk")
    # D1 -> E1
    s.elbow("D1","b","E1","l",[(1012,400),(26,400),(26,yb+28)])
    s.link("E1","F1",cls="loop"); s.link("F1","G1",cls="loop"); s.link("G1","G2a",cls="loop"); s.link("G2a","ge",cls="loop")
    s.link("gs","G2b"); s.link("G2b","G3",cls="loop"); s.link("G3","J1",cls="loop")
    s.elbow("G3","t","E1","t",[(856,436),(102,436)],cls="loop")
    s.text(480,430,"다음 공정","tll","middle")
    s.link("G1","H1","b","t",cls="loop"); s.link("hs","H1","l","r",cls="loop"); s.link("H1","H2","b","t",cls="loop")
    s.elbow("H2","l","E1","b",[(116,yb+172)],cls="loop",offb=14)
    s.link("G2b","H3","b","t",cls="loop"); s.link("H3","H4","b","t",cls="loop")
    s.elbow("H4","b","E1","b",[(724,yb+216),(88,yb+216)],cls="loop",offb=-14)
    # ---- row C
    yc=810
    for i,(k,nm) in enumerate([("K1",["제품야드","이송 대상"]),("L1",["종합판정 대기"]),("N1",["출하지시 대기"]),("P1",["상차편성 대기"]),("Q1",["배차 대기"]),("R1",["입문 대기"]),("R2",["상차 대기"]),("S1",["출문 대기"])]):
        s.node(k,50+i*PT,yc,W,H,[k]+nm,"lwht")
    s.node("Z1",50+8*PT,yc-6,W,68,["Z1","출하완료","원자재불출","스크랩"],"lwht")
    s.dot("ze",1232,yc+28,bold=True)
    s.node("M1",182,yc-78,W,H,["M1","제품충당 대기"],"lwht"); s.node("N2",314,yc-78,W,H,["N2","보관매출 발생"],"lwht")
    s.node("L2",50,yc+96,W,H,["L2","종합판정 보류"],"lwht"); s.node("LA",182,yc+96,W,H,["LA~LW","종합판정 보류","(사유 10개)"],"lwht"); s.node("N3",314,yc+96,W,H,["N3","출하 보류"],"lwht")
    s.elbow("J1","b","K1","l",[(988,706),(26,706),(26,yc+28)])
    for a,b in [("K1","L1"),("L1","N1"),("N1","P1"),("P1","Q1"),("Q1","R1"),("R1","R2"),("R2","S1"),("S1","Z1")]: s.link(a,b)
    s.link("Z1","ze")
    s.link("L1","M1","t","b"); s.link("N1","N2","t","b",both=True); s.link("N1","N3","b","t",both=True)
    s.link("L1","LA","b","t"); s.arrow([(234,yc+76),(102,yc+76),(102,yc+96)])
    # ---- row D
    yd=1010
    s.text(50,yd-16,"아래 세 갈래는 본 흐름 어디에도 연결되어 있지 않다","twarn")
    s.node("U1",50,yd,W,H,["U1","위탁임가공","출고대기"],"lwht"); s.node("U2",182,yd,W,H,["U2","위탁임가공","출고완료"],"lwht")
    s.node("U3",314,yd,124,H,["U3","위탁임가공","입고대기(제품)"],"lwht"); s.node("U4",314,yd+68,124,H,["U4","위탁임가공","입고대기(반제품)"],"lwht")
    s.node("T1",578,yd,W,H,["T1","반납확정 대상"],"lwht"); s.node("T2",710,yd,W,H,["T2","반납인수 대상"],"lwht")
    s.node("W1",974,yd,W,H,["W1","물류기지","입고대기"],"lwht"); s.node("W2",1106,yd,W,H,["W2","물류기지","출하대기"],"lwht")
    s.link("U1","U2"); s.link("U2","U3"); s.arrow([(300,yd+28),(300,yd+96),(314,yd+96)]); s.link("T1","T2"); s.link("W1","W2")
    # ---- problem marks
    s.pm("A2",1)
    for k in ("A3","A6","B4"): s.pm(k,2)
    s.pm("B3",3); s.pm("C3",3)
    s.pmxy(606,yb+2,4)
    s.pm("E1",5,dx=-100)
    s.pm("H1",6); s.pm("H3",6)
    s.pm("LA",7); s.pm("N2",8); s.pm("N3",8)
    s.pm("Q1",9); s.pm("R1",9)
    s.pm("U1",10); s.pm("T1",10); s.pm("W1",10)
    s.pm("Z1",11)
    return s.out()

SW=120; SP=152
def tobe():
    s=S("tobe",1270,900,"To-Be 진행 흐름: 단계 9개, 스텝 24개")
    def st(k,x,y,lines,cls="step",w=SW): return s.node(k,x,y,w,H,lines,cls)
    def chip(k,x,y,lines,cls,w=SW): return s.node(k,x,y,w,40,lines,cls+" chip",code=False)
    # lane 1
    s.band(10,10,1250,220,"원자재 구간 · RM","lane")
    y=50; X=[60+i*SP for i in range(8)]
    s.dot("s0",30,y+28)
    st("RC10",X[0],y,["RC10","입고예정"]); st("QCa",X[1],y,["QC10 · 외관","판정대상"]); st("RC20",X[2],y,["RC20","가입고"]); st("ST1",X[3],y,["ST10","재고 (충당대기)"]); st("PR10",X[4],y,["PR10","불출대상"])
    for a,b in [("s0","RC10"),("RC10","QCa"),("QCa","RC20"),("RC20","ST1"),("ST1","PR10")]: s.link(a,b)
    chip("c1",X[0],y+86,["통관상태 · 입고경로","A2 · A4 · A5"],"attr"); s.link("RC10","c1","b","t",cls="soft dash",head=False)
    chip("c2",X[1],y+86,["판정요청 = 외관","B1"],"ent"); s.link("QCa","c2","b","t",cls="soft dash",head=False)
    chip("c3",X[1],y+132,["불량 → 보류 + 처분","B2 → B3 · B4"],"hold")
    chip("c4",X[3],y+86,["용도 = 원자재판매","A6 · B4"],"attr"); s.link("ST1","c4","b","t",cls="soft dash",head=False)
    s.text(X[5]+10,y+20,"통관·경로·용도·불량은 스텝이 아니다.","tn"); s.text(X[5]+10,y+38,"코일에 붙는 값이라 흐름을 늘리지 않는다.","tn")
    # lane 2
    y2=330
    s.band(10,250,1250,330,"공정 구간 · RM → WP → FG   (모든 공정이 같은 스텝을 쓴다. 어느 공정인지는 현공정 속성)","lane")
    st("PR20",X[0],y2,["PR20","스케줄편성대상"]); st("PR30",X[1],y2,["PR30","보급대상"]); st("PR40",X[2],y2,["PR40","투입대상"]); st("PR50",X[3],y2,["PR50","작업중"])
    st("PR60",X[4],y2,["PR60","출측분기대상"]); st("PK10",X[5],y2,["PK10","포장대상"]); st("PK20",X[6],y2,["PK20","야드이송대상"])
    for a,b in [("PR20","PR30"),("PR30","PR40"),("PR40","PR50"),("PR50","PR60"),("PR60","PK10"),("PK10","PK20")]: s.link(a,b)
    s.elbow("PR10","b","PR20","l",[(X[4]+60,240),(34,240),(34,y2+28)])
    s.elbow("PR60","t","PR20","t",[(X[4]+60,292),(X[0]+60,292)],cls="loop")
    s.text((X[0]+X[4])/2+60,286,"다음 공정이 있으면 되돌아간다 (현공정만 바뀜)","tll","middle")
    st("PR45",X[2],y2+84,["PR45","입측인출대상"],"step new")
    st("CLi",X[3],y2+84,["CL90 · 투입소진","투입 코일 종료"],"endn")
    st("QCn",X[3],y2+168,["QC10 · 부적합","입측 / 출측"])
    s.link("PR40","PR45","b","t"); s.link("PR50","CLi","b","t")
    s.elbow("PR45","b","QCn","l",[(X[2]+60,y2+196)]); s.elbow("PR60","b","QCn","r",[(X[4]+60,y2+196)])
    s.elbow("QCn","b","PR20","b",[(X[3]+60,y2+238),(X[0]+60,y2+238)],cls="loop")
    s.text(X[1]+60,y2+232,"판정 후 재편성","tll","middle")
    s.text(X[5]+6,y2+100,"PR45는 끼워 넣은 스텝의 예 (40과 50 사이).","tn")
    s.text(X[5]+6,y2+118,"작업완료 때 산출 코일이 새 번호로 PR60에서 시작하고,","tn")
    s.text(X[5]+6,y2+136,"투입 코일은 CL90으로 끝난다. 물품형태는 산출 자재의","tn")
    s.text(X[5]+6,y2+154,"유형으로 정해진다.","tn")
    # lane 3
    y3=690
    s.band(10,600,1250,290,"제품 · 출하 구간 · FG","lane")
    st("QCt",X[0],y3,["QC10 · 종합","판정대상"]); st("ST2",X[1],y3,["ST10","재고 (제품)"]); st("SH10",X[2],y3,["SH10","출하지시대기"]); st("SH20",X[3],y3,["SH20","상차편성대기"])
    st("SH30",X[4],y3,["SH30","차량대기"]); st("SH40",X[5],y3,["SH40","상차대기"]); st("SH50",X[6],y3,["SH50","출문대기"]); st("CLs",X[7],y3,["CL90","종료"],"endn",w=96)
    s.dot("te",1244,y3+28,bold=True)
    for a,b in [("QCt","ST2"),("ST2","SH10"),("SH10","SH20"),("SH20","SH30"),("SH30","SH40"),("SH40","SH50"),("SH50","CLs"),("CLs","te")]: s.link(a,b)
    s.elbow("PK20","r","QCt","l",[(1244,y2+28),(1244,590),(34,590),(34,y3+28)])
    s.elbow("QCt","t","SH10","t",[(X[0]+60,652),(X[2]+60,652)])
    s.text(X[1]+60,646,"주문재: 이미 충당됨","tl2","middle")
    chip("d1",X[0],y3+86,["보류 N건","L2 · LA~LW"],"hold"); s.link("QCt","d1","b","t",cls="soft dash",head=False)
    chip("d2",X[2],y3+86,["출하 보류","N3"],"hold"); s.link("SH10","d2","b","t",cls="soft dash",head=False)
    chip("d3",X[2],y3+132,["매출상태 = 보관매출","N2"],"attr")
    chip("d4",X[4]-8,y3+86,["배차: 배차대기·입문대기","Q1 · R1"],"ent",w=136); s.link("SH30","d4","b","t",cls="soft dash",head=False)
    chip("d5",X[7]-12,y3+86,["종료사유","출하·투입소진·스크랩"],"attr"); s.link("CLs","d5","b","t",cls="soft dash",head=False)
    return s.out()

def branches():
    s=S("br",1250,300,"갈래 네 개가 본 흐름에 붙는 자리")
    def row(i,title,items,back=None,fork=None):
        cx=20+(i%2)*625; y=44+(i//2)*150
        s.text(cx,y-12,title,"tl")
        keys=[]
        for j,(t,cls) in enumerate(items):
            k=f"b{i}{j}"; s.node(k,cx+j*150,y,116,52,t,cls); keys.append(k)
        for a,b in zip(keys,keys[1:]): s.link(a,b)
        return keys,y
    k,y=row(0,"외주 공정 (U1 · U2 · U4): 위치 = 위탁가공처",[(["PR20"],"ref"),(["TR10","이송출고대기"],"step"),(["TR20","외부 체류"],"step"),(["TR30","이송입고대기"],"step")])
    s.elbow(k[3],"b",k[0],"b",[(s.P(k[3],"b")[0],y+78),(s.P(k[0],"b")[0],y+78)],cls="loop"); s.text(310,y+72,"돌아오면 다음 공정","tll","middle")
    row(1,"물류기지 (W1 · W2) · 위탁 후 제품 입고 (U3)",[(["ST10","제품"],"ref"),(["TR10","이송출고대기"],"step"),(["TR30","이송입고대기"],"step"),(["SH10","위치=물류기지"],"ref")])
    row(2,"반납 (T1 · T2)",[(["SH50"],"ref"),(["RT10","반납확정대상"],"step"),(["RT20","반납인수대상"],"step"),(["QC10 · 반품"],"ref")])
    k,y=row(3,"원자재 반품 판정 (B3 · C3)",[(["QC10 · 외관","또는 ST10"],"ref"),(["QC10 · 반품","판정대상"],"step"),(["CL90","공급사 반품"],"ref")])
    s.node("b3x",645+450,y,116,52,["ST10","재사용"],"ref")
    s.elbow(k[1],"t","b3x","t",[(s.P(k[1],"t")[0],y-8),(s.P("b3x","t")[0],y-8)])
    return s.out()

COIL=("<g class='coil' transform='translate({x},{y}) scale({k})'>"
"<polygon class='cf' points='80,262 320,232 352,250 112,282'/><polygon class='cf' points='112,282 352,250 352,272 112,304'/><polygon class='cf' points='80,262 112,282 112,304 80,284'/>"
"<line class='cl' x1='130' y1='290' x2='330' y2='263'/><line class='cl' x1='130' y1='297' x2='330' y2='270'/>"
"<path class='cf cb' d='M150,52 L290,24 A95,112 0 0 1 290,248 L150,276 Z'/>"
"<path class='cs' d='M212,39 A95,112 0 0 1 212,263'/><path class='cs' d='M222,37 A95,112 0 0 1 222,261'/><path class='cs' d='M262,29 A95,112 0 0 1 262,253'/><path class='cs' d='M272,27 A95,112 0 0 1 272,251'/>"
"<ellipse class='cf cb' cx='150' cy='164' rx='95' ry='112'/>"
"<ellipse class='cl' cx='150' cy='164' rx='82' ry='97'/><ellipse class='cl' cx='150' cy='164' rx='69' ry='82'/><ellipse class='cl' cx='150' cy='164' rx='56' ry='67'/>"
"<ellipse class='ce' cx='150' cy='164' rx='40' ry='48'/><ellipse class='ce2' cx='160' cy='160' rx='29' ry='37'/>"
"<line class='cs' x1='150' y1='116' x2='150' y2='52'/><line class='cs' x1='150' y1='212' x2='150' y2='276'/>"
"<polyline class='cl' points='262,150 300,170'/>"
"<polygon class='ctag' points='296,166 372,154 382,214 306,226'/><circle class='cf' cx='306' cy='176' r='4'/>"
"<line class='cl' x1='318' y1='180' x2='366' y2='173'/><line class='cl' x1='320' y1='192' x2='368' y2='185'/>"
"<line class='cs' x1='324' y1='202' x2='326' y2='214'/><line class='cl' x1='331' y1='201' x2='333' y2='213'/><line class='cs' x1='337' y1='200' x2='339' y2='212'/><line class='cl' x1='344' y1='199' x2='346' y2='211'/><line class='cs' x1='350' y1='198' x2='352' y2='210'/><line class='cl' x1='357' y1='197' x2='359' y2='209'/><line class='cs' x1='363' y1='196' x2='365' y2='208'/>"
"</g>")

def anatomy():
    s=S("an",1250,500,"To-Be에서 코일 하나가 가지는 것")
    s.raw(COIL.format(x=0,y=90,k=0.92),"mid")
    s.text(150,410,"코일 한 개 (예: 반제품, CR 공정 대기)","tn","middle")
    TX=430; X0=470
    rows=[]
    s.text(X0,30,"진행상태 · 1개","tl"); s.node("st",X0,40,300,50,["PR30  보급대상"],"step"); rows.append(65)
    s.text(X0,122,"속성 10개 · 서로 따로 바뀐다","tl")
    ATT=[("물품형태","반제품"),("현공정 → 다음공정","CR → CA"),("위치","냉연 야드"),("품질판정","합격"),("재고 구분","주문재"),("용도","생산투입"),("입고경로","구매(수입)"),("통관상태","통관완료"),("매출상태","미매출"),("종료사유","(진행 중)")]
    for i,(a,v) in enumerate(ATT): s.node(f"a{i}",X0+(i%5)*154,132+(i//5)*56,144,46,[a,v],"attr",code=False)
    rows+= [155,211]
    s.text(X0,270,"보류 · 0건 이상, 따로 걸리고 따로 풀린다","tl")
    s.node("h0",X0,280,220,44,["품질 · 재질 · 시험중"],"hold",code=False); s.node("h1",X0+230,280,220,44,["품질 · 칼라물성 · 미입력"],"hold",code=False)
    s.node("h2",X0+460,280,220,44,["출하 보류를 걸면 한 건 더"],"ghost",code=False); rows.append(302)
    s.text(X0,352,"연결 엔티티 · 각자의 상태를 가진다","tl")
    for i,t in enumerate([["작업지시 MO"],["판정요청","외관·부적합·반품·종합"],["부적합","입측·출측"],["배차","차량 상태"],["이송 · 반납"]]):
        s.node(f"e{i}",X0+i*154,362,144,46,t,"ent",code=False)
    rows.append(385)
    s.text(X0,436,"이력 · 모든 변경이 이벤트로 남는다","tl")
    ev=["입고","외관판정","충당","불출","스케줄편성","보급"]
    for i,t in enumerate(ev): s.node(f"v{i}",X0+i*128,446,104,34,[t],"ghost",code=False)
    for i in range(len(ev)-1): s.link(f"v{i}",f"v{i+1}")
    rows.append(463)
    s.arrow([(388,250),(TX,250)],head=False); s.arrow([(TX,rows[0]),(TX,rows[-1])],head=False)
    for r in rows: s.arrow([(TX,r),(X0,r)])
    return s.out()

def timeline():
    s=S("tl",1250,330,"한 코일의 하루: 보류 두 건이 겹쳐도 레거시는 하나만 보인다")
    X0=190; PH=84
    tx=lambda h: X0+(h-6)*PH
    for h in range(6,19):
        s.raw(f'<line class="grid" x1="{tx(h)}" y1="34" x2="{tx(h)}" y2="300"/>',"back")
        if h%2==0: s.text(tx(h),24,f"{h:02d}:00","tn","middle")
    def bar(y,a,b,t,cls): s.node(f"b{y}{a}",tx(a)+1,y,tx(b)-tx(a)-2,36,[t],cls+" bar",code=False)
    s.text(20,66,"To-Be 진행상태","tl"); bar(44,6,7,"PK20","step"); bar(44,7,13,"QC10 · 종합","step"); bar(44,13,18,"ST10","step")
    s.text(20,116,"보류 1","tl"); bar(94,7,13,"품질 · 재질 · 시험중","hold")
    s.text(20,166,"보류 2","tl"); bar(144,7,10,"품질 · 칼라물성 · 미입력","hold")
    s.raw(f'<line class="sep" x1="20" y1="200" x2="1230" y2="200"/>',"back")
    s.text(20,246,"레거시 WK_PRG_STS","tl"); bar(224,6,7,"K1","lwht"); bar(224,7,13,"LD (재질 시험중)","lwht"); bar(224,13,18,"M1","lwht")
    s.raw(f'<rect class="gap" x="{tx(7)+1}" y="266" width="{tx(10)-tx(7)-2}" height="22" rx="4"/>',"mid")
    s.text(tx(10)+10,281,"← 이 구간의 칼라물성 미입력(LH)은 LD에 가려 어디에도 남지 않는다","twarn")
    return s.out()

def engine():
    a=S("ea",610,330,"지금: 프로그램마다 상태를 직접 UPDATE")
    SRC=["화면: 입고 · 판정","화면: 출하","L2 실적 배치","ERP 인터페이스"]
    for i,t in enumerate(SRC): a.node(f"s{i}",16,20+i*70,160,46,[t],"lwht",code=False)
    a.node("db",330,70,150,150,["COIL","PRG_CD","WK_PRG_STS"],"db")
    for i in range(4): a.elbow(f"s{i}","r","db","l",[(250,43+i*70),(250,112+i*22)],offb=-33+i*22,cls="loop")
    a.text(215,34,"UPDATE","tll","middle")
    a.node("rp",514,122,84,46,["리포트","IF"],"lwht",code=False); a.link("db","rp")
    a.text(16,318,"전이 규칙은 프로그램 안에 흩어져 있고, 누가 언제 왜 바꿨는지 남지 않는다.","tn")
    b=S("eb",610,330,"To-Be: 모든 변경이 전이 엔진을 지난다")
    for i,t in enumerate(SRC): b.node(f"s{i}",16,20+i*70,150,46,[t],"lwht",code=False)
    b.node("en",236,50,150,190,["전이 엔진","1 중복 이벤트 확인","2 전이 테이블","3 물품형태 허용","4 보류 차단표"],"step")
    for i in range(4): b.elbow(f"s{i}","r","en","l",[(200,43+i*70),(200,100+i*30)],offb=-45+i*30)
    b.text(196,34,"이벤트","tl2","middle")
    b.node("db",430,40,96,120,["COIL","COIL_HOLD","COIL_EVENT"],"db"); b.arrow([(386,100),(430,100)])
    b.node("vw",504,190,100,56,["호환 뷰","PRG_CD ·","WK_PRG_STS"],"attr",code=False); b.elbow("db","b","vw","t",[(478,176),(554,176)],cls="soft")
    b.node("rj",236,262,150,36,["거부 + 사유 기록"],"ghost",code=False); b.link("en","rj","b","t",cls="soft dash")
    b.node("ms",430,262,174,36,["마스터: 스텝·전이·차단표"],"ghost",code=False); b.elbow("ms","l","en","b",[(410,280),(410,252),(350,252)],offb=40,cls="soft dash")
    b.text(16,318,"규칙은 데이터(마스터)에 있고, 모든 변경과 거부가 이력에 남는다.","tn")
    return a.out(),b.out()

def ladder():
    QS=[("새 설비·공정인가?","공정 마스터 + 라우팅 1행","+0","공정용 코드 검토, 카테고리마다 행 추가"),
    ("새 장소인가? (물류기지·위탁처)","위치 마스터 1행","+0","W3 · W4 발번"),
    ("새 검사항목·보류 사유인가?","검사항목 · 보류 유형 1행","+0","L 아래 코드 2~3개 발번"),
    ("차량 · 서류 절차인가?","배차 · 출하 엔티티의 상태 추가","+0","Q · R 사이 코드 추가"),
    ("새 판정 종류인가?","판정 유형 1행 (코일은 QC10 그대로)","+0","반품판정대상처럼 단계마다 코드"),
    ("코일이 새 지점에서 기다리나?","새 스텝 (사이 번호) + 전이 테이블 행","+1","넣을 글자가 없다 (O · V · X · Y)"),
    ("끝나는 방식이 새로운가?","종료사유 1행","+0","Z1 이름에 덧붙임")]
    s=S("ld",1250,40+len(QS)*76+56,"새 프로세스가 생겼을 때의 결정 사다리")
    s.text(140,22,"질문","tl","middle"); s.text(520,22,"To-Be에서 할 일","tl","middle"); s.text(775,22,"새 상태 코드","tl","middle"); s.text(1040,22,"레거시라면","tl","middle")
    prev=None
    for i,(q,a,n,l) in enumerate(QS):
        y=40+i*76; cy=y+26
        k=f"q{i}"; s.nodes[k]=(20,y,240,52)
        s.raw(f'<polygon class="n dia" points="20,{cy} 44,{y} 236,{y} 260,{cy} 236,{y+52} 44,{y+52}"/><text class="t" x="140" y="{cy+4}" text-anchor="middle">{s.esc(q)}</text>')
        s.node(f"a{i}",340,y+3,360,46,[a],"step" if n=="+0" else "warnb",code=False)
        s.node(f"n{i}",730,y+3,90,46,[n],"badge" if n=="+0" else "badge hot",code=False)
        s.node(f"l{i}",860,y+3,370,46,[l],"ghost",code=False)
        s.link(k,f"a{i}"); s.text(300,cy-6,"예","tl2","middle")
        if prev: s.link(prev,k,"b","t")
        prev=k
    y=40+len(QS)*76
    s.node("end",20,y+3,240,40,["기존 속성의 새 값인지 다시 본다"],"ghost",code=False); s.link(prev,"end","b","t")
    s.text(150,108,"아니오","tl2")
    return s.out()
