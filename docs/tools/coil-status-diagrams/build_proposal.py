"""coil-status-proposal.html 생성기. 문제 5쪽(쪽마다 문제 하나) + 쉬운 말로 푼 개선안. `python3 build_proposal.py`"""
import os, sys, html, json
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,HERE)
import diagrams_proposal as dp
import diagrams_asis as da
import diagrams_decision as dd
from codes_data import C
e=html.escape
grid,avail=dp.grid()
POL=[("어디로 가나?","어디로 갑니까?"),("흐름을 타나?","흐름을 탑니까?"),("어디로 들어오나?","어디로 들어옵니까?"),("인수한 뒤에는?","인수한 뒤에는 어떻게 됩니까?"),("어디로 이어지나?","어디로 이어집니까?"),
("들어오는 화살표가 없다. 어느 상태에서 넘어오나?","들어오는 화살표가 없습니다. 어디에서 넘어옵니까?"),("마스터에는 있는데 흐름도에 없다. 언제 쓰나?","코드 표에는 있는데 흐름도에 없습니다. 언제 씁니까?"),("그림에 답이 없는 질문","그림에 답이 없는 물음"),
("원자재 성분 문제는 여기서 생긴다","원자재 성분 문제는 여기서 생깁니다"),("종합판정에서야 보류로 드러난다","종합판정에서야 보류로 드러납니다"),
("보류가 상태 값이라서, 보류를 걸면 원래 있던 자리(진도)가 지워진다. 풀린 뒤 어디로 돌아갈지는 코드에 없다.",""),
("'상태' 한 칸에 여섯 종류의 말이 섞여 있다. 대상과 대기를 가르는 기준도 마스터에 없다.","")]
def pol(svg):
    for a,b in POL: svg=svg.replace(a,b).replace(html.escape(a,quote=True),b)
    return svg
def fig(svg,cap=""): return f'<figure class="flat"><div class="scroll">{svg}</div>'+(f'<figcaption>{cap}</figcaption>' if cap else '')+'</figure>'
def chip(t,label,x): return f'<span class="chip {t}"><i>{label}</i>{e(x)}</span>'
def pg(n,pid,tags,title,sub,body): return f'<section class="pg" id="{pid}"><div class="pgh"><span class="pgn">{n}</span><div>{tags}<h2>{title}</h2><p>{sub}</p></div></div>{body}</section>'
TP=lambda n: f'<span class="tag p">문제 {n}</span>'
TI=lambda t: f'<span class="tag i">{t}</span>'
def so(items): return '<div class="so"><h4>그래서 생기는 일</h4><ul>'+"".join(f"<li>{x}</li>" for x in items)+'</ul></div>'
def easy(t): return f'<div class="easy"><b>쉽게 말하면</b><p>{t}</p></div>'
def goto(n,t): return f'<p class="goto">이 문제의 개선은 <a href="#p{n}">{n}쪽 {t}</a>에 있습니다.</p>'

# ---------- 문제 쪽 재료 ----------
KB=[("보류",12),("판정 유형",7),("장소",7),("품질 결과",4),("설비 위치",4),("그 밖 8종류",13)]
bars="".join(f'<div class="kb"><span>{n}</span><i style="width:{v*7}%"></i><b>{v}</b></div>' for n,v in KB)
MINI=[("A2","선상통관",["어디까지: 입고 전","통관 상태","있는 곳: 배 위"]),("U4","위탁임가공 입고대기(반제품)",["어디까지: 돌아오는 중","있는 곳: 위탁처","물품형태: 반제품"]),("N2","보관매출 발생",["어디까지: 출하지시 대기","매출 상태"])]
mini="".join(f'<div class="mini"><div class="exl"><b>{c}</b><span>{e(n)}</span></div><ul>{"".join(f"<li>{e(x)}</li>" for x in xs)}</ul></div>' for c,n,xs in MINI)
TWOS=[("A2","선상통관"),("B2","불량"),("C2","재고"),("G2","작업 중"),("H2","입측부적합판정 대상"),("L2","종합판정보류"),("N2","보관매출 발생"),("R2","상차대기"),("T2","반납인수 대상"),("U2","위탁임가공 출고완료"),("W2","물류기지 출하대기")]
twos="".join(f"<span><b>{c}</b>{e(n)}</span>" for c,n in TWOS)
used=set("ABCDEFGHIJKLMNPQRSTUWZ")
alpha="".join(f'<span class="al {"u" if ch in used else "f"}{" late" if ch=="I" else ""}">{ch}</span>' for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
lsub="".join(f'<span class="al {"u" if ch in "ACDEFHJKLW" else "f"}">{ch}</span>' for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
PAIRS=[("D","원자재 작업대기","D1","불출대상"),("E","지시대기","E1","스케쥴편성 대상"),("F","작업대기","F1","보급 대상"),("K","제품 입고대기","K1","제품야드이송 대상"),("J","포장작업대기","J1","포장작업 대상"),("P","상차편성대기","P1","상차편성대기")]
pairs="".join(f'<tr class="{"ok" if a==b else "bad"}"><td><b>{p}</b> {e(a)}</td><td><b>{w}</b> {e(b)}</td><td>{"같음" if a==b else "다름"}</td></tr>' for p,a,w,b in PAIRS)
CAT=[("진도 L","공통: 제품 종합판정","제품종합결과조회: 종합판정 보류"),("진도 Z","공통: 출하완료, 원자재불출완료","제품종합결과조회: 출하완료"),("E1","공통: 스케쥴편성 대상","외주공정: 지시대기"),("Z1","공통: 출하완료, 원자재불출, 스크랩","출하: 출하완료, 원자재불출완료")]
cat="".join(f'<tr class="bad"><td><b>{c}</b></td><td>{e(a)}</td><td>{e(b)}</td></tr>' for c,a,b in CAT)

# ---------- 개선 쪽 재료 ----------
ph5="".join(f"<div><b>{n}</b><span>{nm}</span><small>{e(df)}</small></div>" for n,nm,df in dp.PH)
OPS={"입고":[("입고운송","원자재가 오는 중입니다. 입고예정 등록부터 도착까지이고 통관도 여기에 들어갑니다"),("외관판정","도착한 원자재의 겉모습을 보고 판정합니다"),("입고","가입고하고 입고를 확정합니다"),("보관","야드에서 쓸 곳이 정해지기를 기다립니다. 원자재, 반제품, 제품 모두 같습니다"),("반품판정","돌려보낼지를 판정합니다")],
"생산":[("불출","야드에서 꺼내 공정으로 보냅니다"),("생산 공정","산세, 냉연, 소둔처럼 공정마다 작업 하나입니다. 지금 쓰는 공정 코드를 그대로 씁니다"),("부적합 인출","문제가 발견된 코일을 라인에서 빼냅니다"),("부적합판정","빼낸 코일을 어떻게 할지 판정합니다"),("외주가공","위탁처에 보내 가공하고 돌려받습니다"),("포장","포장합니다"),("야드이송","제품 야드로 옮깁니다"),("종합판정","제품의 품질을 종합해서 판정합니다")],
"출하":[("출하지시","출하지시를 기다립니다"),("상차","상차편성부터 차량 도착, 상차, 출문 전까지입니다"),("물류기지 이송","물류기지로 옮깁니다"),("반납","나갔던 코일이 되돌아옵니다")]}
ops="".join(f'<div class="opg {k}"><h3>{k} 구간 <small>{len(v)}종</small></h3><dl>{"".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a,b in v)}</dl></div>' for k,v in OPS.items())
PHX=[("생산 공정 (예: 냉연)",["작업지시는 있고 스케줄에는 아직 없습니다","스케줄에 올랐고 보급을 기다립니다","입측에 도착해 투입을 기다립니다","작업 중입니다","작업이 끝나 출측 처리를 기다립니다"],["E1","F1","G1","G2","G3"]),
("상차",["출하지시가 났고 상차편성 전입니다","상차편성이 됐고 차량을 기다립니다","차량이 들어와 상차를 기다립니다","상차 중입니다","상차가 끝나 출문을 기다립니다"],["P1","Q1 · R1","R2","코드 없음","S1"]),
("외관판정",["판정할 차례입니다","","","판정 중입니다","결과가 나와 처분을 기다립니다"],["B1","","","코드 없음","B2"])]
phx="".join("<tr><th>"+e(n)+"</th>"+"".join((f'<td><p>{e(t)}</p><span class="lg{" none" if c=="코드 없음" else ""}">{"지금: " if c!="코드 없음" else ""}{c}</span></td>' if t else '<td class="na">쓰지 않음</td>') for t,c in zip(ts,cs))+"</tr>" for n,ts,cs in PHX)
# 변환기 데이터
PHN={1:"대기",2:"편성",3:"준비",4:"진행",5:"마감"}
pos={}
for b,nm,usedp,cells,note in dp.ROWS:
    for p,txt in cells.items():
        for tok in txt.split():
            if tok=="LA~LW":
                for c in ["LA","LC","LD","LE","LF","LH","LJ","LK","LL","LW"]: pos[c]=(nm,p)
            elif "(" not in tok: pos[tok]=(nm,p)
pos["Z1"]=("종료",0)
conv={}
for code,name,_,form,extra in C:
    opn,p=pos[code]
    if opn.startswith("생산 공정"): opn="생산 공정 (예: 냉연)"
    xs=[[t,v] for t,v in extra if t!="ent" or v.startswith("부적합")]
    conv[code]={"n":name,"o":opn,"p":p,"f":form,"x":xs}
assert len(conv)==56
btns="".join(f'<button type="button" class="lc" data-c="{c[0]}" id="lc-{c[0]}">{c[0]}</button>' for c in C)
WALK=[("입고예정을 등록했습니다","입고운송",2,"A1","입고 구간이 시작됩니다"),("배가 도착해 통관 중입니다","입고운송",4,"A2","통관 상태는 코일 정보에 적습니다"),("공장에 도착했습니다","외관판정",1,"B1",""),("외관판정 합격, 가입고했습니다","입고",4,"C1",""),("입고를 확정했습니다","보관",1,"C2",""),
("작업지시에 충당했습니다","불출",1,"D1","생산 구간이 여정에 붙습니다"),("야드에서 불출했습니다","산세",1,"E1",""),("스케줄에 편성했습니다","산세",2,"F1",""),("입측에 보급했습니다","산세",3,"G1",""),("투입했습니다","산세",4,"G2",""),("작업을 마쳤습니다","산세",5,"G3",""),
("출측 처리를 마쳤습니다","냉연",1,"E1","지금은 다시 E1입니다. 개선안은 냉연 1입니다"),("냉연을 끝까지 마쳤습니다","포장",1,"J1","냉연 2~5는 산세와 같습니다"),("포장을 마쳤습니다","야드이송",1,"K1",""),("제품 야드에 옮겼습니다","종합판정",1,"LD","재질 시험이 안 끝나 보류 1건이 붙습니다"),
("시험에 합격했습니다","보관",1,"M1","보류가 0건이 되어 종합판정이 끝납니다"),("주문에 충당했습니다","출하지시",1,"N1","출하 구간이 여정에 붙습니다"),("출하지시를 냈습니다","상차",1,"P1",""),("상차편성을 했습니다","상차",2,"Q1 · R1","차량 상태는 배차 쪽에서 봅니다"),("차량이 들어왔습니다","상차",3,"R2",""),("상차를 시작했습니다","상차",4,"없음","지금은 이 순간을 나타내는 코드가 없습니다"),("상차를 마쳤습니다","상차",5,"S1",""),("출문했습니다","종료",0,"Z1","종료사유 = 출하")]
def dots(k): return '<span class="dots">'+"".join(f'<i class="{"on" if i<k else ""}"></i>' for i in range(5))+'</span>'
walk="".join(f'<tr><td class="wn">{i+1}</td><td>{e(ev)}</td><td class="wo"><b>{e(op)}</b>{(" "+str(p)+" "+PHN[p]+dots(p)) if p else ""}</td><td class="lgc">{lg}</td><td class="wm">{e(m)}</td></tr>' for i,(ev,op,p,lg,m) in enumerate(WALK))
NP=[("새 도금 라인 가동","공정 구간 코드를 그대로 쓸지 검토하고, 카테고리마다 행을 추가합니다","작업 표에 한 줄을 넣고 라우팅에 올립니다"),
("출하 전 재검사 절차 신설","N과 P 사이에 넣을 글자가 없습니다. 남은 글자를 순서와 무관하게 써야 합니다","작업 표에 '출하전검사' 한 줄, 출하 구간에 한 칸을 넣습니다"),
("품질 항목 '표면조도' 추가","L 아래에 미입력, 시험중, 불합격 코드를 2~3개 발번합니다","검사항목 표에 한 줄을 넣습니다. 보류는 조합으로 생깁니다"),
("두 번째 물류기지 개설","W3, W4를 발번합니다","위치 표에 한 줄을 넣습니다"),
("원자재를 위탁가공 보내기 시작","U5(위탁임가공 입고대기(원자재))를 발번합니다","할 일이 없습니다. 원자재 코일의 여정에 외주가공 작업이 들어갑니다"),
("차량 사전예약 절차 신설","Q와 R 사이에 코드를 추가합니다","상차 작업이 '2 편성'으로 넘어가는 조건에 예약을 넣습니다")]
np="".join(f'<tr><td>{e(a)}</td><td class="p"><span class="bd r">발번</span>{e(b)}</td><td class="i"><span class="bd g">코드 0</span>{e(c)}</td></tr>' for a,b,c in NP)
def jb(n,done,cur,dash=0): return '<div class="jb">'+"".join(f'<span class="{"d" if i<done else ("c" if i==cur else ("n" if i>=n-dash else ""))}"></span>' for i in range(n))+'</div>'
MOCK=[("C24-0817-03","반제품",jb(14,6,6,2),"냉연 · 3 준비",3,"","냉연 입측","G1"),
("H24-1102-11","원자재",jb(4,1,1),"외관판정 · 1 대기",1,'<span class="hb">원자재 성분 미입력 · 불출 앞에서 막음</span>',"원자재 야드","B1"),
("C24-0809-07","제품",jb(12,10,10),"종합판정 · 1 대기",1,'<span class="hb">재질 시험중</span><span class="hb">칼라물성 미입력</span>',"제품 야드","LD"),
("C24-0730-02","제품",jb(14,13,13),"상차 · 2 편성",2,'<span class="hb at">보관매출</span>',"물류기지","Q1"),
("C24-0812-05","반제품",jb(13,6,6,2),"외주가공 · 4 진행",4,"","위탁가공처","U2")]
mock="".join(f'<div class="rw"><span class="cn">{c}</span><span>{f}</span>{j}<span class="now"><b>{e(now)}</b>{dots(k)}</span><span>{h or "–"}</span><span>{e(loc)}</span><span class="lgc">{lg}</span></div>' for c,f,j,now,k,h,loc,lg in MOCK)
SUM=[(1,"코드 하나가 너무 많은 것을 말합니다","진행만 담은 코드 18 / 56","물음마다 자리를 따로 둡니다: 작업, 단계, 보류, 코일 정보","섞임 0",7),
(2,"새 일이 생길 때마다 코드를 만들어야 합니다","남은 글자 3","작업은 표에 한 줄, 단계는 다섯 개로 고정합니다","발번 0",14),
(3,"보류가 가려지고 늦게 드러납니다","동시에 1건, 걸 수 있는 곳 2곳","보류는 건마다 따로, 어느 작업에서나 겁니다. 막을 자리도 정합니다","여러 건, 모든 작업",11),
(4,"다음에 어디로 가는지가 프로그램 속에만 있습니다","출구 없는 코드 21 / 55","코일마다 여정을 갖습니다. 다음 작업이 여정에 적혀 있습니다","출구 없는 상태 0",12),
(5,"같은 코드가 화면마다 다른 말을 합니다","이름이 같은 쌍 3 / 11","뜻은 표 한 곳에 두고, 화면은 여정 위의 위치와 다섯 단계를 보여줍니다","정의 1곳",15)]
summ="".join(f'<tr><td class="p"><b>문제 {n}. {e(p)}</b></td><td class="n">{e(x)}</td><td class="ar">→</td><td class="i"><b>{e(i)}</b> <a href="#p{to}">{to}쪽</a></td><td class="m">{e(m)}</td></tr>' for n,p,x,i,m,to in SUM)
FAQ=[("코드를 전부 새로 외워야 하나요?","외울 것은 숫자 다섯 개뿐입니다. 작업 이름은 냉연, 포장, 상차처럼 지금 현장에서 쓰는 말 그대로입니다."),
("지금 쓰는 E1, G2 같은 코드는 못 보게 되나요?","이행 기간에는 화면에 옛 코드를 함께 보여줍니다. 시스템이 작업과 단계에서 옛 코드를 계산합니다. 사람이 따로 입력하지 않습니다."),
("진도코드는 없어지나요?","진도는 '여정에서 몇 번째 일인가'로 바뀝니다. 글자 하나 대신 '14칸 중 7번째'처럼 실제 진도율이 나옵니다."),
("다섯 단계를 다 쓰지 않는 일도 있나요?","있습니다. 포장은 대기와 진행만 씁니다. 작업마다 쓰는 단계만 씁니다."),
("다섯 단계로 모자라는 일이 생기면요?","단계를 늘리지 않고 일을 둘로 나눕니다. 예를 들어 보급을 따로 봐야 하면 '보급'을 작업으로 만듭니다. 그래야 숫자의 뜻이 어디서나 같게 유지됩니다."),
("보류가 걸렸는데 작업이 계속되면 위험하지 않나요?","보류마다 어디서 막을지를 정합니다. 바로 멈춰야 하는 보류는 지금 자리에서 막도록 정하면 됩니다. 정하지 않은 보류가 생기지 않게 기본값을 둡니다."),
("새 공정이 생기면 누가 무엇을 하나요?","기준정보 담당이 작업 표에 한 줄을 넣고 라우팅에 올립니다. 상태 코드 발번과 프로그램 수정은 없습니다."),
("지금 리포트와 ERP 인터페이스는 어떻게 되나요?","옛 코드를 계산해서 그대로 넘겨 줄 수 있습니다. 받는 쪽은 준비되는 대로 새 값으로 바꾸면 됩니다.")]
faq="".join(f'<div><h4>{e(q)}</h4><p>{e(a)}</p></div>' for q,a in FAQ)
NAVG=[("문제","",[(1,"섞인 정보"),(2,"발번"),(3,"보류"),(4,"흐름"),(5,"이름")]),("조건","n",[(6,"다른 시스템"),(7,"걸린 코드"),(8,"원칙")]),("1안","o1",[(9,"한 장"),(10,"풀리는 정도"),(11,"새 일")]),("2안","g",[(12,"한 장"),(13,"여정 · 보류"),(14,"변환"),(15,"새 일")]),("판단","r",[(16,"비교"),(17,"시기"),(18,"권고"),(19,"결정")])]
nav="".join(f'<b class="{c}">{g}</b>'+"".join(f'<a href="#p{n}">{n} {e(t)}</a>' for n,t in items) for g,c,items in NAVG)
idx="".join(f'<a href="#p{n}"><b>{n}</b><span>{e(t)}</span><em>{e(x)}</em></a>' for n,t,x in [(1,"코드 하나가 너무 많은 것을 말합니다","18 / 56"),(2,"새 일이 생길 때마다 코드를 만들어야 합니다","남은 글자 3"),(3,"보류가 가려지고 늦게 드러납니다","한 번에 1건"),(4,"다음에 어디로 가는지가 프로그램 속에만 있습니다","21 / 55"),(5,"같은 코드가 화면마다 다른 말을 합니다","3 / 11쌍")])

def keys(items,cls=""): return f'<div class="keys {cls}">'+"".join(f"<div>{x}</div>" for x in items)+'</div>'
def part(letter,title,sub): return f'<div class="part"><b>{letter}</b><div><h2>{title}</h2><p>{sub}</p></div></div>'
T1=lambda: '<span class="tag o1">1안</span>'
T2=lambda: '<span class="tag i">2안</span>'
HZ=[("여러 작업이 한 코드로","냉연 1과 소둔 1이 모두 E1로 나갑니다","안전"),("옛 코드가 없던 순간","포장 중, 상차 중 등 16칸","직전 코드를 그대로 내보냄"),("보류 여러 건","바깥에는 한 건만 나갑니다","우선순위 규칙"),
("먼 곳에서 막는 보류","코일은 움직이는데 바깥은 보류인 줄 모름","바깥이 보는 보류는 지금 자리에서 막음"),("새 작업","옛 코드에 없는 일","가장 가까운 코드로 지정"),("바뀌는 시점","값은 같아도 나가는 때가 다르면 어긋남","값과 시각을 함께 대조")]
hz="".join(f'<div><b>{i+1}</b><h4>{e(a)}</h4><p>{e(b)}</p><span>{e(c)}</span></div>' for i,(a,b,c) in enumerate(HZ))
ASK=["어느 코드를 씁니까 (진도 / 작업진행상태, 값 목록)","받기만 합니까, 보내기도 합니까","값을 보고 무엇을 판단합니까","모르는 코드가 오면 어떻게 됩니까","고치고 시험할 수 있는 때가 언제입니까","상태가 바뀌는 순간에 맞춰 도는 처리가 있습니까"]
ask="".join(f'<li>{e(x)}</li>' for x in ASK)

P=[]
P.append(part("A","지금의 문제","한 쪽에 하나씩, 다섯 가지"))
P.append(pg(1,"p1",TP(1),"코드 하나가 너무 많은 것을 말합니다","코드 하나가 네 가지 물음에 한꺼번에 답합니다.",
f"""{fig(dp.dissect())}
<div class="vs"><div><div class="bigline"><b>18</b><span>56개 중 "어디까지 왔나"만 말하는 코드.<br>나머지 38개에는 아래가 섞여 있습니다.</span></div><div class="kbs">{bars}</div></div><div><div class="minis">{mini}</div></div></div>
{keys(["값이 하나 늘면 코드가 여러 개 늡니다 (U3 · U4 → U5)","판정 대기 전체를 보려면 코드 7개","E1~G3은 원자재인지 반제품인지 모름"],"p")}"""))
P.append(pg(2,"p2",TP(2),"새 일이 생길 때마다 코드를 새로 만들어야 합니다","글자는 업무 순서대로, 숫자는 그 글자 밑에 매겼기 때문입니다.",
f"""<div class="vs"><div><h3>글자: 26개 중 22개 사용</h3><div class="alpha">{alpha}</div><h3>출하 전 재검사를 넣을 자리</h3><div class="gapx"><span>M</span><span>N</span><span class="q">?</span><span>P</span><span>Q</span></div></div>
<div><h3>숫자 "2"의 뜻 11가지</h3><div class="twos">{twos}</div><h3>L 아래의 영문 둘째 자리</h3><div class="alpha sm">{lsub}</div></div></div>
{keys(["쓸 수 있는 글자는 V · X · Y 셋","검사항목 1개가 늘면 코드 2~3개","56개의 뜻을 하나하나 외워야 함"],"p")}"""))
P.append(pg(3,"p3",TP(3),"보류가 가려지고, 늦게 드러납니다","보류가 상태 값 가운데 하나이기 때문입니다.",
f"""{fig(dp.legacy_timeline())}{fig(pol(da.holdmap()))}
{keys(["보류가 두 건이어도 하나만 남습니다","걸 수 있는 자리는 L과 N 두 곳","걸면 원래 자리가 지워집니다"],"p")}"""))
P.append(pg(4,"p4",TP(4),"다음에 어디로 가는지가 프로그램 속에만 있습니다","코드 표에는 코드와 이름만 있습니다.",
f"""<div class="vs wide"><div>{fig(pol(da.deadends(False)))}</div><div><div class="bigline col"><b>21<i>/ 55</i></b><span>흐름도에서 나가는 화살표가 없는 코드</span></div><div class="bigline col"><b>3</b><span>들어오는 화살표가 없는 갈래<br>(위탁임가공 · 반납 · 물류기지)</span></div></div></div>
{fig(dp.loop5())}
{keys(["새 프로세스 = 프로그램 여러 개 수정","다음 상태는 프로그램을 아는 사람만 압니다","작업 중(G2)만으로는 몇 번째 공정인지 모름"],"p")}"""))
P.append(pg(5,"p5",TP(5),"같은 코드가 화면마다 다른 말을 합니다","뜻을 한 곳에 정해 두지 않고 화면 영역마다 행을 복사합니다.",
f"""<div class="vs"><div><h3>같은 것을 가리키는 11쌍 중 이름이 같은 것은 3쌍</h3><div class="scroll"><table class="cmp"><tbody>{pairs}</tbody></table></div></div>
<div><h3>복사한 43행 중 4행은 이름이 다름</h3><div class="scroll"><table class="cmp"><tbody>{cat}</tbody></table></div></div></div>
{fig(pol(da.naming()))}
{keys(["진도 화면과 작업진행상태 화면의 말이 다릅니다","순차는 56개 중 1개만 입력","대상과 대기를 가르는 기준이 없습니다"],"p")}"""))

P.append(part("B","새로 고려할 것: 다른 시스템","진도코드와 작업진행상태는 MES 밖에서도 쓰입니다"))
P.append(pg(6,"p6",'<span class="tag n">조건</span>',"이 코드를 MES 밖에서도 씁니다","많이 바꿀수록 다른 시스템을 고치고 시험해야 할 위험이 커집니다.",
f"""{fig(dd.sysmap())}
{keys(["ERP에는 진도코드를 보냅니다 (확인됨)","L2 두 곳은 어느 코드를 어떻게 쓰는지 조사가 먼저입니다","값을 보내오거나 값으로 판단하는 곳이 가장 위험합니다"],"n")}"""))
P.append(pg(7,"p7",'<span class="tag n">조건</span>',"어느 코드가 어느 시스템에 걸려 있습니까","걸린 시스템에 따라 코드를 네 묶음으로 나눌 수 있습니다.",
f"""{fig(dd.usemap())}
<div class="vs"><div class="side n"><h3>시스템마다 물어볼 것</h3><ol class="ask">{ask}</ol></div>
<div class="side n"><h3>이 그림이 정하는 것</h3>{keys(["ERP만 걸린 묶음은 바꾸기 쉽습니다","물류 L2 · 제어 L2가 걸린 묶음은 가장 나중에","조사 결과로 이 그림을 다시 그립니다"],"col")}</div></div>"""))
P.append(pg(8,"p8",'<span class="tag n">원칙</span>',"바깥과의 약속은 그대로 두고, 안쪽만 바꿉니다","두 안 모두 다른 시스템이 받는 값은 지금과 같습니다.",
f"""{fig(dd.contract())}
{keys(["옛 코드를 만드는 곳은 변환 표 한 곳뿐","1안은 저장한 값을 그대로, 2안은 계산해서 내보냄","바깥을 고치는 일은 필요할 때 따로 정합니다"],"n")}"""))

P.append(part("C","1안: 최대한 덜 바꾸는 개선","코드는 그대로 두고 옆에 덧붙입니다"))
P.append(pg(9,"p9",T1(),"1안 한 장: 코드는 그대로, 옆에 덧붙입니다","코드 56개의 값과 뜻을 그대로 둡니다. 모자란 것은 새 칸과 새 표로 채웁니다.",
f"""{fig(dd.opt1())}
{keys(["바깥 시스템은 아무것도 달라지지 않습니다","화면과 조회 조건도 지금 코드 그대로","코드는 더 섞이지 않게 멈춰 둡니다"],"o1")}"""))
P.append(pg(10,"p10",T1(),"1안으로 문제 다섯 가지가 풀리는 정도","셋은 거의 풀리고, 둘은 절반만 풀립니다.",
f"""{fig(dd.harvey(1),"채워진 만큼 풀립니다. 평가는 이 제안의 판단입니다.")}
{keys(["보류, 흐름, 이름은 1안으로도 크게 나아집니다","섞인 정보와 발번은 뿌리가 남습니다","코드와 새 칸에 같은 정보가 두 번 있어 맞춰야 합니다"],"o1")}"""))
P.append(pg(11,"p11",T1(),"1안에서 새 일이 생기면","대부분은 표에 한 줄입니다. 새 대기 지점이 생길 때는 코드를 발번하고 바깥을 확인해야 합니다.",
f"""{fig(dd.scen(1))}
{keys(["일곱 가지 중 넷은 발번","발번한 코드를 쓰는 L2는 그때마다 확인 · 시험","ERP는 진도 글자가 그대로라 영향 없음"],"o1")}"""))

P.append(part("D","2안: 획기적으로 바꾸는 개선","안쪽을 작업 × 단계로 바꾸고, 바깥에는 옛 코드를 계산해 보냅니다"))
P.append(pg(12,"p12",T2(),"2안 한 장: 글자는 하는 일, 숫자는 그 일의 진행","지금의 코드 56개가 모두 이 표에 놓입니다. 가로 다섯 칸은 늘지 않습니다.",
f"""<p class="motto sm">숫자의 뜻은 어디서나 같습니다. <b>냉연 3</b>도 <b>상차 3</b>도 "준비"입니다.</p>
{fig(grid)}
<div class="conv"><div><h3>아는 코드를 눌러 보세요</h3><div class="cbtns">{btns}</div></div><aside class="detail" id="detail" aria-live="polite"></aside></div>"""))
P.append(pg(13,"p13",T2(),"가는 길은 여정에, 막는 것은 보류에","다음 일은 여정에 적혀 있습니다. 보류는 정해 둔 자리 앞에서만 막습니다.",
f"""{fig(dp.journey())}{fig(dp.moves())}
{keys(["다음 공정은 여정의 다음 칸","부적합은 칸을 끼워 넣고, 충당 · 출하는 구간을 붙입니다","보류는 건마다 따로, 어느 작업에서나"],"i")}"""))
P.append(pg(14,"p14",T2(),"바깥에는 옛 코드를 계산해서 보냅니다","2안의 위험은 이 변환이 지금과 똑같으냐 하나로 모입니다.",
f"""{fig(dd.translate())}
<h3>변환이 어긋날 수 있는 여섯 곳과 대응</h3><div class="hz">{hz}</div>
{keys(["지난 이력을 다시 돌려 값과 시각을 대조합니다","한 건도 어긋나지 않아야 다음 묶음으로 넘어갑니다","어긋나는 묶음은 1안 방식으로 남깁니다"],"i")}"""))
P.append(pg(15,"p15",T2(),"2안에서 새 일이 생기면","상태 코드를 만들지 않습니다. 바깥으로는 가장 가까운 옛 코드가 나갑니다.",
f"""{fig(dd.scen(2))}{fig(dp.insert_example())}
{keys(["일곱 가지 모두 표에 한 줄","바깥 시스템은 고칠 것이 없습니다","바깥이 새 일을 구분해야 할 때만 인터페이스를 고칩니다"],"i")}"""))

P.append(part("E","비교와 판단","획기적으로 바꿀 것인가, 덜 바꿀 것인가"))
P.append(pg(16,"p16",T1()+" "+T2(),"두 안 비교: 풀리는 정도와 수정 위험","2안이 더 많이 풀고, 1안이 가동 때 더 안전합니다.",
f"""<h3>문제가 풀리는 정도</h3>{fig(dd.harvey())}<h3>수정 위험</h3>{fig(dd.heat(),"위험 등급은 조사 전의 판단입니다. 7쪽의 조사 결과로 다시 매깁니다.")}"""))
P.append(pg(17,"p17",T1()+" "+T2(),"위험을 언제 집니까","1안은 새 코드가 생길 때마다 조금씩, 2안은 가동 때 한 번입니다.",
f"""{fig(dd.curve())}
{keys(["1안: 지금은 안전, 바뀔 때마다 바깥 확인","2안: 가동 때 변환 검증이 크고, 그 뒤는 바깥과 무관","새 프로세스가 잦을수록 2안이 유리합니다"])}"""))
P.append(pg(18,"p18",'<span class="tag r">권고</span>',"둘 중 하나가 아니라, 묶음별로 넘어갑니다","토대는 두 안이 같습니다. 그 위에서 바깥 위험이 작은 묶음부터 2안으로 옮깁니다.",
f"""{fig(dd.roadmap())}
{keys(["토대와 묶음 1은 어느 안이든 합니다. 후회할 일이 없습니다","묶음마다 관문에서 멈출 수 있습니다","목표는 2안, 가동 범위는 조사와 대조 결과로 정합니다"],"r")}"""))
P.append(pg(19,"p19",'<span class="tag r">권고</span>',"조사 결과에 따라 이렇게 정합니다","세 가지 물음의 답이 묶음마다 길을 정합니다.",
f"""{fig(dd.tree())}
<div class="three"><div><h3>지금 정할 것</h3><ul><li>바깥으로 나가는 값은 그대로 둡니다</li><li>토대(변환 표, 보류 표, 전이 엔진)는 만듭니다</li></ul></div><div><h3>조사 뒤 정할 것</h3><ul><li>묶음 3 · 4를 가동 때 옮길지</li><li>L2를 고칠 수 있는 때</li></ul></div><div><h3>알려 주실 것</h3><ul><li>L2 두 곳이 쓰는 코드와 쓰는 방식</li><li>ERP가 진도코드로 하는 일</li></ul></div></div>
<p class="cap">작업 이름, 단계 이름, 묶음 나누기, 위험 등급은 제안입니다. L2가 쓰는 코드는 코드 이름으로 짐작한 것이며 조사로 확정합니다. 숫자의 근거는 도식 모음(coil-status-diagrams.html), 두 안의 정의는 docs/coil-status-options.md에 있습니다.</p>"""))

css=open('style.css',encoding='utf-8').read()+open('proposal.css',encoding='utf-8').read()
js=open('proposal.js',encoding='utf-8').read()
page=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>코일 상태 개선 제안</title>
<style>{css}</style>
</head>
<body>
<header class="top">
  <div class="wrap">
    <p class="eyebrow">MES 재구축 · 진도코드와 작업진행상태</p>
    <h1>코일 상태 개선 제안</h1>
    <p class="lede">문제 다섯 가지, 다른 시스템과의 연결, 덜 바꾸는 1안과 획기적으로 바꾸는 2안, 그리고 둘 사이의 판단을 그림으로 보여줍니다.</p>
    <div class="idx">{idx}</div>
  </div>
</header>
<nav class="pnav" aria-label="쪽"><div class="wrap">{nav}</div></nav>
<main class="wrap">
{"".join(P)}
</main>
<script>const CONV={json.dumps(conv,ensure_ascii=False)};
{js}</script>
</body>
</html>'''
out=os.path.join(HERE,'..','..','coil-status-proposal.html')
open(out,'w',encoding='utf-8').write(page); print(len(page),"avail",avail)
