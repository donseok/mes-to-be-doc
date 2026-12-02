"""제안서(coil-status-proposal.html)용 도식. 개선안 = 작업 x 진행 단계 5개 + 여정 + 게이트형 보류."""
from svgkit import S
PH=[("1","대기","차례가 됐습니다"),("2","편성","계획에 올랐습니다"),("3","준비","자리에 왔습니다"),("4","진행","하는 중입니다"),("5","마감","뒤처리를 기다립니다")]
# (구간, 작업, 쓰는 단계, {단계: 레거시 코드}, 다른 자리로 가는 정보)
ROWS=[
("입고","입고운송",{2,4,5},{2:"A1",4:"A2",5:"A3 A4 A5"},"A2 통관 · A4 A5 입고경로 → 코일 정보"),
("입고","외관판정",{1,4,5},{1:"B1",5:"B2"},"B2 불량 → 품질 결과"),
("입고","입고",{4},{4:"C1"},""),
("입고","보관",{1},{1:"C2 M1 A6 B4"},"A6 B4 용도 → 코일 정보"),
("입고","반품판정",{1,4,5},{1:"B3 C3 I1"},""),
("생산","불출",{1,4},{1:"D1"},""),
("생산","생산 공정 (공정마다 한 줄)",{1,2,3,4,5},{1:"E1",2:"F1",3:"G1",4:"G2",5:"G3 H3"},"H3 → 부적합 표시"),
("생산","부적합 인출",{1,4},{1:"H1"},""),
("생산","부적합판정",{1,4,5},{1:"H2 H4"},"H2 H4 입측·출측 → 부적합 건"),
("생산","외주가공",{1,2,4,5},{1:"E1(외주)",2:"U1",4:"U2",5:"U3 U4"},"U3 U4 → 물품형태"),
("생산","포장",{1,4},{1:"J1"},""),
("생산","야드이송",{1,4},{1:"K1"},""),
("생산","종합판정",{1,4,5},{1:"L1 L2 LA~LW"},"L2 LA~LW → 보류 11건"),
("출하","출하지시",{1},{1:"N1 N2 N3 W2"},"N2 매출 · N3 보류 · W2 위치"),
("출하","상차",{1,2,3,4,5},{1:"P1",2:"Q1 R1",3:"R2",5:"S1"},"Q1 R1 → 차량 상태"),
("출하","물류기지 이송",{1,2,4,5},{5:"W1"},""),
("출하","반납",{1,3,4},{1:"T1",3:"T2"},""),
]
def grid():
    X0=262; CWd=150; RH=31; HY=14; HH=58; Y0=HY+HH+10
    H=Y0+len(ROWS)*RH+50
    s=S("gr",1250,H,"작업 x 진행 단계 격자에 놓은 레거시 코드 56개")
    for i,(n,nm,df) in enumerate(PH):
        x=X0+i*CWd; a=12
        pts=f"{x},{HY} {x+CWd-a-4},{HY} {x+CWd-4},{HY+HH/2} {x+CWd-a-4},{HY+HH} {x},{HY+HH} {x+a},{HY+HH/2}" if i else f"{x},{HY} {x+CWd-a-4},{HY} {x+CWd-4},{HY+HH/2} {x+CWd-a-4},{HY+HH} {x},{HY+HH}"
        s.raw(f'<polygon class="n step" points="{pts}"/>')
        s.text(x+CWd/2,HY+24,f"{n} {nm}","th","middle"); s.text(x+CWd/2,HY+43,df,"tl2","middle")
    s.text(X0+5*CWd+10,HY+24,"다른 자리로 가는 정보","tl"); s.text(72,HY+24,"작업","tl"); s.text(72,HY+43,"(표로 관리)","tl2")
    prev=None; start=0; avail=0
    bands=[]
    for r,(b,nm,used,cells,note) in enumerate(ROWS):
        y=Y0+r*RH
        if b!=prev:
            if prev: bands.append((prev,start,r))
            prev=b; start=r
        s.raw(f'<line class="grid" x1="62" y1="{y+RH}" x2="1240" y2="{y+RH}"/>',"back")
        s.text(72,y+20,nm,"t")
        for p in range(1,6):
            if p not in used: continue
            x=X0+(p-1)*CWd
            if p in cells:
                s.raw(f'<rect class="n step" x="{x+4}" y="{y+4}" width="{CWd-14}" height="{RH-8}" rx="5"/><text class="tc" x="{x+CWd/2-3}" y="{y+20}" text-anchor="middle">{s.esc(cells[p])}</text>')
            else:
                avail+=1; s.raw(f'<rect class="n avail" x="{x+4}" y="{y+4}" width="{CWd-14}" height="{RH-8}" rx="5"/>')
        if note: s.text(X0+5*CWd+10,y+20,note,"tl2")
    bands.append((prev,start,len(ROWS)))
    for b,a,z in bands:
        cls={"입고":"lraw","생산":"lpnk","출하":"lwht"}[b]
        s.raw(f'<rect class="n {cls}" x="10" y="{Y0+a*RH+3}" width="44" height="{(z-a)*RH-6}" rx="6"/><text class="tl" x="32" y="{Y0+(a+z)/2*RH+4}" text-anchor="middle">{b}</text>')
    y=Y0+len(ROWS)*RH+10
    s.raw(f'<rect class="n endn" x="{X0+4}" y="{y}" width="{CWd-14}" height="26" rx="5"/><text class="tc" x="{X0+CWd/2-3}" y="{y+17}" text-anchor="middle">Z1</text>')
    s.text(72,y+17,"종료 (종료사유와 함께)","t")
    s.raw(f'<rect class="n avail" x="{X0+2*CWd+4}" y="{y}" width="40" height="26" rx="5"/>')
    s.text(X0+2*CWd+54,y+17,f"= 그 작업이 쓰는 단계인데 지금은 코드가 없는 칸 ({avail}칸)","tl2")
    return s.out(),avail

ST=["입고운송","외관판정","입고","보관","불출","산세","냉연","소둔","포장","야드이송","종합판정","보관","출하지시","상차"]
def journey():
    s=S("jn",1250,300,"코일 한 개의 여정과 지금 위치, 게이트")
    y=150; X=[58+i*84 for i in range(len(ST))]; cur=6
    def br(a,b,t,dash=False):
        xa=X[a]-30; xb=X[b]+30; d=' stroke-dasharray="5 4"' if dash else ''
        s.raw(f'<polyline class="a soft" points="{xa},{52} {xa},{44} {xb},{44} {xb},{52}"{d}/>',"back"); s.text((xa+xb)/2,36,t,"tl","middle")
    br(0,3,"입고 구간"); br(4,11,"생산 구간 · 충당할 때 붙음"); br(12,13,"출하 구간 · 출하 충당할 때 붙음",True)
    s.raw(f'<line class="trk done" x1="{X[0]}" y1="{y}" x2="{X[cur]}" y2="{y}"/><line class="trk" x1="{X[cur]}" y1="{y}" x2="{X[11]}" y2="{y}"/><line class="trk fut" x1="{X[11]}" y1="{y}" x2="{X[13]+56}" y2="{y}"/>',"back")
    for i,n in enumerate(ST):
        x=X[i]
        if i<cur: s.raw(f'<circle class="stn done" cx="{x}" cy="{y}" r="10"/><polyline class="chk" points="{x-4.5},{y} {x-1},{y+3.5} {x+5},{y-3.5}"/>')
        elif i==cur: s.raw(f'<circle class="stn cur" cx="{x}" cy="{y}" r="15"/><circle class="stn dotc" cx="{x}" cy="{y}" r="6"/>')
        elif i>=12: s.raw(f'<circle class="stn fut" cx="{x}" cy="{y}" r="10"/>')
        else: s.raw(f'<circle class="stn" cx="{x}" cy="{y}" r="10"/>')
        s.text(x,y+34,n,"tl" if i==cur else "t","middle")
    s.raw(f'<circle class="dot end" cx="{X[13]+62}" cy="{y}" r="8"/>'); s.text(X[13]+62,y+34,"종료","t","middle")
    # gate
    gx=(X[12]+X[13])/2
    s.raw(f'<path class="a loop dash" d="M{X[5]},{y-14} C{X[5]+30},{y-66} {gx-90},{y-66} {gx},{y-30}"/>',"back")
    s.raw(f'<rect class="gate" x="{gx-3}" y="{y-30}" width="6" height="60" rx="2"/>')
    s.text((X[5]+gx)/2,y-64,"산세 때 걸린 보류: 여신 보류 (옛 코드가 없는 새 보류)","twarn","middle")
    s.text(gx,y+58,"막는 자리","twarn","middle"); s.text(gx,y+74,"상차 앞에서 막습니다","tl2","middle")
    # current callout
    cx=X[cur]
    for k in range(5): s.raw(f'<circle class="pd{" on" if k<3 else ""}" cx="{cx-28+k*14}" cy="{y+58}" r="5"/>')
    s.text(cx,y+84,"냉연 · 3 준비","th","middle"); s.text(cx,y+104,"작업 14개 중 7번째 · 옛 코드로는 G1","tl2","middle")
    s.text(20,288,"지나온 작업은 채워지고, 다음 작업은 여정에 이미 놓여 있습니다. 새 보류는 정해 둔 막는 자리에서만 막습니다.","tn")
    return s.out()

def moves():
    s=S("mv",1250,330,"예외를 처리하는 세 가지 동작")
    def stn(k,x,y,name,cls="",w=92): return s.node(k,x,y,w,34,[name],cls,code=False)
    # row 1
    y=24; s.text(20,y+14,"다음 작업으로","th"); s.text(20,y+32,"고리가 직선이 됩니다","tl2")
    xs=[250,318,386,454,522]
    for i,c in enumerate(["E1","F1","G1","G2","G3"]): s.node("l"+c,xs[i],y,56,34,[c],"lpnk")
    for a,b in zip(["E1","F1","G1","G2"],["F1","G1","G2","G3"]): s.link("l"+a,"l"+b,cls="loop")
    s.elbow("lG3","b","lE1","b",[(550,y+52),(278,y+52)],cls="loop"); s.text(414,y+66,"지금: 공정이 바뀌어도 같은 코드로 되돌아갑니다","tll","middle")
    s.text(628,y+22,"→","th","middle")
    for i,n in enumerate(["산세","냉연","소둔","포장"]):
        stn("n"+str(i),680+i*130,y,n,"step")
        if i: s.link("n"+str(i-1),"n"+str(i))
        for k in range(5): s.raw(f'<circle class="pd on" cx="{680+i*130+18+k*14}" cy="{y+48}" r="4"/>' if i<1 else f'<circle class="pd" cx="{680+i*130+18+k*14}" cy="{y+48}" r="4"/>')
    # row 2
    y=132; s.text(20,y+14,"끼워 넣기","th"); s.text(20,y+32,"부적합 · 재작업 · 재검사","tl2")
    stn("a0",250,y,"냉연","step"); stn("a1",400,y,"부적합 인출","hold",w=110); stn("a2",568,y,"부적합판정","hold",w=110); stn("a3",736,y,"냉연 (재투입)","step",w=120); stn("a4",914,y,"소둔","step")
    for a,b in [("a0","a1"),("a1","a2"),("a2","a3"),("a3","a4")]: s.link(a,b)
    s.raw(f'<polyline class="a soft dash" points="390,{y-10} 390,{y+44} 866,{y+44} 866,{y-10} 390,{y-10}"/>',"back")
    s.text(628,y+62,"부적합이 나면 여정에 작업이 끼어듭니다. 새 코드는 만들지 않습니다.","tl2","middle")
    # row 3
    y=244; s.text(20,y+14,"구간 붙이기","th"); s.text(20,y+32,"충당 · 출하 · 반납","tl2")
    segs=[("입고 구간","lraw",None),("생산 구간","lpnk","충당"),("출하 구간","lwht","출하 충당"),("반납 구간","ghost","반납 요청")]
    for i,(n,c,trig) in enumerate(segs):
        x=250+i*236; s.node("g"+str(i),x,y,150,34,[n],c,code=False)
        if i: s.link("g"+str(i-1),"g"+str(i)); s.text(x-43,y-6,trig,"tll","middle")
    s.text(628,y+62,"구간은 미리 다 정해 두지 않습니다. 일이 생길 때 그 구간의 작업들이 여정 끝에 붙습니다.","tl2","middle")
    return s.out()

def holds():
    s=S("hd",1250,330,"보류 두 건이 겹칠 때: 현행은 하나만, 개선안은 둘 다")
    X0=230; PHh=80; tx=lambda h: X0+(h-6)*PHh
    for h in range(6,19):
        s.raw(f'<line class="grid" x1="{tx(h)}" y1="30" x2="{tx(h)}" y2="300"/>',"back")
        if h%2==0: s.text(tx(h),22,f"{h:02d}:00","tn","middle")
    def bar(y,a,b,t,cls): s.node(f"b{y}{a}",tx(a)+1,y,tx(b)-tx(a)-2,34,[t],cls+" bar",code=False)
    s.text(20,62,"지금의 작업진행상태","tl"); s.text(20,78,"값 하나","tl2")
    bar(42,6,7,"K1","lwht"); bar(42,7,13,"LD (재질 시험중)","lwht"); bar(42,13,18,"M1","lwht")
    s.raw(f'<rect class="gap" x="{tx(7)+1}" y="82" width="{tx(10)-tx(7)-2}" height="20" rx="4"/>',"mid")
    s.text(tx(10)+10,96,"← 칼라물성 미입력(LH)은 LD에 가려 어디에도 남지 않습니다","twarn")
    s.raw(f'<line class="sep" x1="20" y1="124" x2="1230" y2="124"/>',"back")
    s.text(20,164,"개선: 작업 · 단계","tl"); bar(144,6,7,"야드이송 4","step"); bar(144,7,13,"종합판정 1 대기","step"); bar(144,13,18,"보관 1 대기","step")
    s.text(20,212,"보류 1","tl"); s.text(20,228,"출하지시 앞에서 막음","tl2"); bar(192,7,13,"품질 · 재질 · 시험중","hold")
    s.text(20,260,"보류 2","tl"); s.text(20,276,"출하지시 앞에서 막음","tl2"); bar(240,7,10,"품질 · 칼라물성 · 미입력","hold")
    s.text(tx(13)+10,262,"보류가 0건이 되면 종합판정이 끝나고 다음 작업(보관)으로 넘어갑니다","tl2")
    return s.out()
if __name__=="__main__":
    g,a=grid(); print("avail",a,len(g))
    codes=" ".join(v for r in ROWS for v in r[3].values()).split(); print(len(codes))

# ---------- 쉬운 설명용 추가 도식 ----------
def dissect():
    s=S("ds",1250,250,"코드 LK 하나에 들어 있는 네 가지 정보")
    s.node("c",30,70,300,110,["LK","종판보류_Coil재질 불합격(할당)"],"lwht big")
    P=[("어디까지 왔습니까","제품 종합판정 차례","step"),("멈췄습니까","보류 중","hold"),("왜 멈췄습니까","재질 불합격","hold"),("무슨 기준입니까","할당된 주문의 기준","attr")]
    for i,(q,a,cls) in enumerate(P):
        y=16+i*58
        s.node(f"q{i}",520,y,220,44,[q],"ghost",code=False); s.node(f"a{i}",800,y,400,44,[a],cls,code=False)
        s.elbow("c","r",f"q{i}","l",[(430,125),(430,y+22)]); s.link(f"q{i}",f"a{i}")
    return s.out()

def loop5():
    s=S("l5",1250,190,"세 고리가 모두 E1로 돌아온다")
    xs=[60,230,400,570,740]
    for i,(c,n) in enumerate([("E1","스케쥴편성 대상"),("F1","보급대상"),("G1","투입대상"),("G2","작업 중"),("G3","출측분기 대상")]):
        s.node(c,xs[i],70,130,50,[c,n],"lpnk")
    for a,b in [("E1","F1"),("F1","G1"),("G1","G2"),("G2","G3")]: s.link(a,b,cls="loop")
    s.elbow("G3","t","E1","t",[(805,40),(125,40)],cls="loop"); s.text(465,32,"산세가 끝나도 E1, 냉연이 끝나도 E1, 소둔이 끝나도 E1","tll","middle")
    s.node("H",920,70,150,50,["H2 · H4","부적합 판정 후"],"lpnk")
    s.elbow("H","b","E1","b",[(995,150),(125,150)],cls="loop"); s.text(560,168,"부적합 판정이 끝나도 E1","tll","middle")
    s.text(1090,90,"E1만 봐서는","tn"); s.text(1090,108,"몇 번째 공정인지","tn"); s.text(1090,126,"알 수 없습니다","tn")
    return s.out()

def legacy_timeline():
    s=S("lt",1250,150,"보류가 두 건이어도 값은 하나만 저장된다")
    X0=230; PHh=80; tx=lambda h: X0+(h-6)*PHh
    for h in range(6,19):
        s.raw(f'<line class="grid" x1="{tx(h)}" y1="30" x2="{tx(h)}" y2="130"/>',"back")
        if h%2==0: s.text(tx(h),22,f"{h:02d}:00","tn","middle")
    def bar(y,a,b,t,cls): s.node(f"b{y}{a}",tx(a)+1,y,tx(b)-tx(a)-2,34,[t],cls+" bar",code=False)
    s.text(20,62,"작업진행상태","tl"); s.text(20,78,"저장되는 값","tl2")
    bar(42,6,7,"K1","lwht"); bar(42,7,13,"LD (재질 시험중)","lwht"); bar(42,13,18,"M1","lwht")
    s.text(20,112,"실제로 걸린 것","tl")
    s.raw(f'<rect class="gap" x="{tx(7)+1}" y="92" width="{tx(10)-tx(7)-2}" height="30" rx="4"/>',"mid")
    s.text((tx(7)+tx(10))/2,112,"칼라물성 미입력 (LH)","twarn","middle")
    s.text(tx(10)+10,112,"← 같은 시간에 걸려 있었지만 LD에 가려 어디에도 남지 않습니다","twarn")
    return s.out()

def _row(s,y,names,cur,gate,done_cls="done"):
    X=[330+i*200 for i in range(len(names))]
    s.raw(f'<line class="trk done" x1="{X[0]}" y1="{y}" x2="{X[cur]}" y2="{y}"/><line class="trk" x1="{X[cur]}" y1="{y}" x2="{X[-1]}" y2="{y}"/>',"back")
    for i,n in enumerate(names):
        x=X[i]
        if i<cur: s.raw(f'<circle class="stn done" cx="{x}" cy="{y}" r="11"/><polyline class="chk" points="{x-4.5},{y} {x-1},{y+3.5} {x+5},{y-3.5}"/>')
        elif i==cur: s.raw(f'<circle class="stn cur" cx="{x}" cy="{y}" r="16"/><circle class="stn dotc" cx="{x}" cy="{y}" r="6"/>')
        else: s.raw(f'<circle class="stn" cx="{x}" cy="{y}" r="11"/>')
        s.text(x,y+36,n,"th" if i==cur else "t","middle")
    gx=(X[gate-1]+X[gate])/2
    s.raw(f'<rect class="gate" x="{gx-3}" y="{y-26}" width="6" height="52" rx="2"/>')
    for k in range(5): s.raw(f'<circle class="pd{" on" if k<3 else ""}" cx="{X[cur]-28+k*14}" cy="{y+54}" r="5"/>')
    return X,gx
def analogy():
    s=S("ag",1250,420,"건강검진에 빗댄 코일 상태의 세 가지 질문")
    s.text(40,96,"건강검진","th"); s.text(40,116,"검사실을 차례로 돕니다","tl2")
    X,gx=_row(s,90,["접수","채혈","X-ray","초음파","내시경"],2,4)
    s.text(X[2],168,"X-ray · 검사실 앞에서 대기","tl2","middle")
    s.text(gx,44,"금식을 안 했다면","twarn","middle"); s.text(gx,60,"내시경 앞에서만 막힙니다","twarn","middle")
    s.raw('<line class="sep" x1="30" y1="200" x2="1220" y2="200"/>',"back")
    s.text(40,316,"코일","th"); s.text(40,336,"작업을 차례로 거칩니다","tl2")
    X,gx=_row(s,310,["입고","산세","냉연","포장","출하지시"],2,4)
    s.text(X[2],388,"냉연 · 3 준비","tl2","middle")
    s.text(gx,252,"재질 시험이 안 끝났다면","twarn","middle"); s.text(gx,268,"출하지시 앞에서만 막힙니다","twarn","middle")
    for x,t in [(X[2],"① 무슨 일 차례인가  ② 어디까지 됐나"),(gx,"③ 무엇이 막고 있나")]:
        s.raw(f'<line class="a soft dash" x1="{x}" y1="176" x2="{x}" y2="232"/>',"back")
    s.node("k1",X[2]-150,186,300,28,["① 무슨 일 차례인가 · ② 어디까지 됐나"],"step",code=False)
    s.node("k2",gx-95,186,190,28,["③ 무엇이 막고 있나"],"hold",code=False)
    return s.out()

def insert_example():
    s=S("ie",1250,250,"출하 전 재검사를 넣기 전과 후의 출하 구간")
    def row(y,names,new=None,label=""):
        s.text(30,y+22,label,"th")
        prev=None
        for i,n in enumerate(names):
            k=f"r{y}{i}"; s.node(k,200+i*210,y,150,38,[n],"step new" if i==new else ("endn" if n=="종료" else "step"),code=False)
            if prev: s.link(prev,k)
            prev=k
            if n!="종료":
                for d in range(5): s.raw(f'<circle class="pd" cx="{200+i*210+47+d*14}" cy="{y+52}" r="4"/>')
    row(30,["출하지시","상차","종료"],label="지금의 출하 구간")
    row(140,["출하지시","출하전검사","상차","종료"],new=1,label="작업 하나를 넣은 뒤")
    s.text(200+210+75,222,"새로 넣은 작업(출하 전 재검사). 다섯 단계는 처음부터 갖고 있습니다","tll","middle")
    s.text(880,60,"기준정보에서 하는 일","th")
    s.text(880,84,"1. 작업 표에 '출하전검사' 한 줄을 넣습니다","tn")
    s.text(880,104,"2. 출하 구간의 순서에 작업 하나를 넣습니다","tn"); s.text(880,124,"3. 새 일의 실적 입력을 만듭니다","tn")
    s.text(1040,166,"새 상태 코드 0개","th"); s.text(1040,186,"전이 규칙 수정 없음","th")
    return s.out()
