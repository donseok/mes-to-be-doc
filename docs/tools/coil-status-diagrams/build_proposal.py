"""coil-status-proposal.html 생성기: 문제 한 페이지 요약 + 문제 대비 개선. `python3 build_proposal.py`"""
import os, sys, html
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,HERE)
import diagrams_proposal as dp
e=html.escape
grid,avail=dp.grid()
def fig(svg,cap=""): return f'<figure class="flat"><div class="scroll">{svg}</div>'+(f'<figcaption>{cap}</figcaption>' if cap else '')+'</figure>'
def chip(t,label,x): return f'<span class="chip {t}"><i>{label}</i>{e(x)}</span>'
TWOS=[("A2","선상통관"),("B2","불량"),("C2","재고"),("G2","작업 중"),("H2","입측부적합판정 대상"),("L2","종합판정보류"),("N2","보관매출 발생"),("R2","상차대기"),("T2","반납인수 대상"),("U2","위탁임가공 출고완료"),("W2","물류기지 출하대기")]
twos="".join(f"<span><b>{c}</b>{e(n)}</span>" for c,n in TWOS)
used=set("ABCDEFGHIJKLMNPQRSTUWZ")
mini_al="".join(f'<span class="{"" if ch in used else "f"}"></span>' for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
mini_st="".join(f'<span class="{"h" if ch in "LN" else ""}">{ch}</span>' for ch in "ABCDEFGHJKLMNPQRSZ")
ph5="".join(f"<div><b>{n}</b><span>{nm}</span><small>{e(df)}</small></div>" for n,nm,df in dp.PH)
EX=[("A2","선상통관",[("op","작업","입고운송"),("step","단계","4 진행"),("attr","속성","통관상태 = 선상통관")]),
("LK","종판보류_Coil재질 불합격(할당)",[("op","작업","종합판정"),("step","단계","1 대기"),("hold","보류","품질 · 재질 · 불합격 · 할당주문 기준")]),
("U4","위탁임가공 입고대기(반제품)",[("op","작업","외주가공"),("step","단계","5 마감"),("attr","속성","물품형태 = 반제품"),("attr","속성","위치 = 위탁가공처")]),
("N2","보관매출 발생",[("op","작업","출하지시"),("step","단계","1 대기"),("attr","속성","매출상태 = 보관매출")])]
ex="".join(f'<div class="rowx"><div class="exl"><b>{c}</b><span>{e(n)}</span></div><div class="exa" aria-hidden="true"></div><div class="exr">{"".join(chip(t,l,x) for t,l,x in ch)}</div></div>' for c,n,ch in EX)
NP=[("새 도금 라인 가동","공정 구간 코드를 그대로 쓸지 검토, 카테고리마다 행 추가","작업 마스터 1행 + 라우팅","0"),
("출하 전 재검사 절차 신설","N과 P 사이에 넣을 글자가 없다. 남은 글자를 순서와 무관하게 사용","작업 '출하전검사' 1행 + 출하 구간에 한 칸","0"),
("품질 항목 '표면조도' 추가","L 아래 미입력·시험중·불합격 코드 2~3개 발번","검사항목 1행. 보류는 조합으로 생긴다","0"),
("두 번째 물류기지 개설","W3 · W4 발번","위치 마스터 1행","0"),
("원자재를 위탁가공 보내기 시작","U5(위탁임가공 입고대기(원자재)) 발번","없음. 원자재 코일의 여정에 외주가공 작업이 들어간다","0"),
("차량 사전예약 절차 신설","Q와 R 사이 코드 추가","상차 작업의 '2 편성'으로 넘어가는 조건에 예약을 추가","0")]
np="".join(f'<tr><td>{e(a)}</td><td class="p"><span class="bd r">발번</span>{e(b)}</td><td class="i"><span class="bd g">코드 {n}</span>{e(c)}</td></tr>' for a,b,c,n in NP)
def jb(n,done,cur,dash=0): return '<div class="jb">'+"".join(f'<span class="{"d" if i<done else ("c" if i==cur else ("n" if i>=n-dash else ""))}"></span>' for i in range(n))+'</div>'
def dots(k): return '<span class="dots">'+"".join(f'<i class="{"on" if i<k else ""}"></i>' for i in range(5))+'</span>'
MOCK=[("C24-0817-03","반제품",jb(14,6,6,2),"냉연 · 3 준비",3,"","냉연 입측","G1"),
("H24-1102-11","원자재",jb(4,1,1),"외관판정 · 1 대기",1,'<span class="hb">원자재 성분 미입력 · 게이트 불출</span>',"원자재 야드","B1"),
("C24-0809-07","제품",jb(12,10,10),"종합판정 · 1 대기",1,'<span class="hb">재질 시험중</span><span class="hb">칼라물성 미입력</span>',"제품 야드","LD"),
("C24-0730-02","제품",jb(14,13,13),"상차 · 2 편성",2,'<span class="hb at">보관매출</span>',"물류기지","Q1"),
("C24-0812-05","반제품",jb(13,6,6,2),"외주가공 · 4 진행",4,"","위탁가공처","U2")]
mock="".join(f'<div class="rw"><span class="cn">{c}</span><span>{f}</span>{j}<span class="now"><b>{e(now)}</b>{dots(k)}</span><span>{h or "–"}</span><span>{e(loc)}</span><span class="lgc">{lg}</span></div>' for c,f,j,now,k,h,loc,lg in MOCK)
SUM=[("코드에 다른 정보가 섞여 있다","18 / 56","질문마다 자리 하나: 작업, 단계, 보류, 속성","섞임 0"),
("새 프로세스마다 코드를 발번한다","남은 글자 3","작업은 마스터 데이터, 단계는 5개로 영구 고정","발번 0"),
("보류가 가려지고 늦게 드러난다","동시 1건 · 2곳","보류는 건별로 따로, 어느 작업에서나, 게이트로 막는 자리를 정한다","N건 · 모든 작업"),
("흐름의 규칙이 프로그램 속에 있다","출구 없음 21","여정이 데이터다. 다음 작업은 항상 여정에 놓여 있다","출구 없음 0"),
("같은 코드가 화면마다 다른 말을 한다","이름 일치 3 / 11","뜻은 마스터 한 곳. 화면은 여정 위의 위치와 5단계를 그대로 보여준다","정의 1곳")]
summ="".join(f'<tr><td class="p"><b>{e(p)}</b></td><td class="n">{e(n)}</td><td class="ar">→</td><td class="i"><b>{e(i)}</b></td><td class="m">{e(m)}</td></tr>' for p,n,i,m in SUM)
NAV=[("p1","문제 요약"),("p2","개선의 핵심"),("p3","① 섞인 정보"),("p4","② 발번"),("p5","③ 보류"),("p6","④ 흐름"),("p7","⑤ 화면"),("p8","한눈에"),("p9","조건과 결정")]
nav='<b>문제</b>'+f'<a href="#p1">1 {NAV[0][1]}</a>'+'<b class="g">개선</b>'+"".join(f'<a href="#{i}">{n+2} {e(t)}</a>' for n,(i,t) in enumerate(NAV[1:]))
css=open('style.css',encoding='utf-8').read()+open('proposal.css',encoding='utf-8').read()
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
    <p class="lede">지금의 문제를 한 페이지로 요약하고, 문제마다 개선점을 짝지어 보여준다. 숫자의 근거와 상세 분석은 <a href="coil-status-diagrams.html">도식 모음</a>에 있다.</p>
  </div>
</header>
<nav class="pnav" aria-label="페이지"><div class="wrap">{nav}</div></nav>
<main class="wrap">

<section class="pg" id="p1">
  <div class="pgh"><span class="pgn">1</span><div><span class="tag p">문제</span><h2>상태 코드 한 칸에 모든 것을 담았다</h2><p>진도코드 22개와 작업진행상태 56개, 현업 흐름도를 세어서 나온 다섯 가지다.</p></div></div>
  <div class="p5">
    <div class="pc"><span class="no">문제 ①</span><h3>코드에 다른 정보가 섞여 있다</h3><div class="big">38<i>/ 56</i></div><div class="viz"><div class="sbar"><span class="a" style="width:32%">18</span><span class="b" style="width:68%">38</span></div></div><p>진행 단계만 말하는 코드는 18개다. 나머지에는 보류, 판정, 장소, 차량, 매출이 함께 들어 있다.</p></div>
    <div class="pc"><span class="no">문제 ②</span><h3>새 프로세스마다 코드를 발번한다</h3><div class="big">3<i>글자 남음</i></div><div class="viz"><div class="mini-al">{mini_al}</div></div><p>알파벳 22개를 썼다. 둘째 자리 숫자에도 규칙이 없어 "2"의 뜻이 11가지다.</p></div>
    <div class="pc"><span class="no">문제 ③</span><h3>보류가 가려지고 늦게 드러난다</h3><div class="big">1<i>건만 저장</i></div><div class="viz"><div class="mini-st">{mini_st}</div></div><p>보류 코드는 L과 N 두 곳뿐이다. 원자재 성분 문제도 제품 종합판정(L)에서야 코일을 멈춘다.</p></div>
    <div class="pc"><span class="no">문제 ④</span><h3>흐름의 규칙이 프로그램 속에 있다</h3><div class="big">21<i>/ 55</i></div><div class="viz"><svg viewBox="0 0 200 54" width="100%" height="54" role="img" aria-label="출구가 없는 상태"><rect x="2" y="13" width="62" height="28" rx="6" fill="var(--sheet)" stroke="var(--line-strong)"/><text x="33" y="32" text-anchor="middle" font-size="12" font-weight="700" fill="var(--ink)" font-family="var(--mono)">B4</text><line x1="64" y1="27" x2="128" y2="27" stroke="var(--warn)" stroke-width="1.6" stroke-dasharray="4 3"/><circle cx="150" cy="27" r="17" fill="none" stroke="var(--warn)" stroke-width="1.6" stroke-dasharray="4 3"/><text x="150" y="33" text-anchor="middle" font-size="18" font-weight="700" fill="var(--warn)">?</text></svg></div><p>흐름도에서 나가는 화살표가 없는 코드다. 다음에 어디로 가는지 마스터에도 그림에도 없다.</p></div>
    <div class="pc"><span class="no">문제 ⑤</span><h3>같은 코드가 화면마다 다른 말을 한다</h3><div class="big">3<i>/ 11 쌍</i></div><div class="viz"><div class="neq"><b>D</b> 원자재 작업대기<em>≠</em><b>D1</b> 불출대상<br><b>K</b> 제품 입고대기<em>≠</em><b>K1</b> 야드이송 대상</div></div><p>뜻이 같은 진도·작업진행상태 쌍 가운데 이름이 같은 것이다. 순차는 56개 중 1개만 입력돼 있다.</p></div>
  </div>
  <div class="root">
    <div><h4>원인은 하나</h4><p class="one">코드 한 칸에 <mark>단계 + 속성 + 보류 + 결과</mark>를 담았고, 그 코드값에 <mark>순서와 계층</mark>까지 담았다.</p></div>
    <div><h4>그래서 생기는 일</h4><ul><li>새 프로세스 = 코드 발번 + 프로그램 수정</li><li>품질 보류가 빠지거나 늦게 걸린다</li><li>화면과 재고 집계가 서로 맞지 않는다</li></ul></div>
  </div>
</section>

<section class="pg" id="p2">
  <div class="pgh"><span class="pgn">2</span><div><span class="tag i">개선의 핵심</span><h2>상태 코드를 발번하지 않는 구조로 바꾼다</h2><p>코드를 다시 정리하는 것이 아니라, 코드가 늘어날 이유를 없앤다.</p></div></div>
  <p class="motto">글자는 <b>하는 일</b>, 숫자는 <b>그 일의 진행</b>.<br>숫자의 뜻은 어디서나 같다.</p>
  <div class="vs">
    <div class="side p"><span class="tag p">지금</span><h3>숫자는 글자에 딸려 있고, 글자마다 뜻이 다르다</h3><p>둘째 자리 "2"가 뜻하는 것 11가지:</p><div class="twos">{twos}</div><p>그래서 코드를 하나 만들 때마다 뜻을 새로 정하고, 56개를 외워야 한다.</p></div>
    <div class="side i"><span class="tag i">개선</span><h3>숫자는 다섯 개로 고정하고, 모든 일이 같이 쓴다</h3><div class="ph5">{ph5}</div><div class="eqs"><span><b>냉연 3</b> 냉연 준비</span><span><b>상차 3</b> 상차 준비</span><span><b>외주가공 4</b> 외주 진행</span><span><b>종합판정 1</b> 판정 대기</span></div><p>"하는 일"은 공정 코드처럼 마스터 데이터로 관리한다. 새 일이 생겨도 숫자는 그대로다.</p></div>
  </div>
  <div class="q3">
    <div class="s"><small>질문 1</small><h4>무슨 일 차례인가</h4><p>작업. 입고, 판정, 각 공정, 포장, 상차 같은 일의 종류.</p><span class="fix">마스터 데이터</span></div>
    <div class="s"><small>질문 2</small><h4>그 일이 어디까지 됐나</h4><p>진행 단계. 대기, 편성, 준비, 진행, 마감.</p><span class="fix">5개로 영구 고정</span></div>
    <div class="h"><small>질문 3</small><h4>무엇이 막고 있나</h4><p>보류. 건마다 따로 걸리고 따로 풀린다.</p><span class="fix">코일 1 : 보류 N</span></div>
    <div class="a"><small>코일의 사실</small><h4>무엇이고 어디에 있나</h4><p>물품형태, 위치, 품질, 재고 구분, 매출 상태.</p><span class="fix">속성</span></div>
  </div>
</section>

<section class="pg" id="p3">
  <div class="pgh"><span class="pgn">3</span><div><span class="tag p">문제 ①</span> <span class="tag i">개선</span><h2>섞인 정보 → 질문마다 자리 하나</h2><p>코드 하나가 답하던 여러 질문을 나눠 놓는다. 왼쪽이 지금의 코드, 오른쪽이 개선 후의 표현이다.</p></div></div>
  <div class="vs">
    <div class="side p"><span class="tag p">지금</span><h3>코드 56개 중 38개에 13종류의 정보가 섞여 있다</h3><p>정보 종류별로 그것을 담고 있는 코드 수 (한 코드가 두 종류를 담은 경우 9개 포함):</p><div class="kbs"><div class="kb"><span>보류</span><i style="width:84%"></i><b>12</b></div><div class="kb"><span>판정 유형</span><i style="width:49%"></i><b>7</b></div><div class="kb"><span>장소</span><i style="width:49%"></i><b>7</b></div><div class="kb"><span>품질 결과</span><i style="width:28%"></i><b>4</b></div><div class="kb"><span>설비 위치</span><i style="width:28%"></i><b>4</b></div><div class="kb"><span>그 밖 8종류</span><i style="width:91%"></i><b>13</b></div></div><p>값이 하나 늘면 코드가 곱으로 는다. 위탁임가공 입고대기가 제품(U3)·반제품(U4)으로 갈린 것이 그 예다.</p></div>
    <div class="side i"><span class="tag i">개선</span><h3>같은 코드를 풀어 쓰면</h3>{ex}</div>
  </div>
  <p class="res">작업과 단계는 "어디까지 왔나"만 말한다. 보류, 장소, 물품형태가 바뀌어도 작업과 단계는 그대로다.</p>
</section>

<section class="pg" id="p4">
  <div class="pgh"><span class="pgn">4</span><div><span class="tag p">문제 ②</span> <span class="tag i">개선</span><h2>코드 발번 → 작업 × 단계 격자</h2><p>지금의 코드 56개를 격자에 놓았다. 세로는 작업(마스터 데이터), 가로는 고정된 다섯 단계다. 칸 안의 글자가 그 자리에 해당하는 지금의 코드다.</p></div></div>
  {fig(grid,"생산 공정은 한 줄로 그렸지만 실제로는 산세, 냉연, 소둔처럼 공정마다 한 줄이다. 공정이 늘어도 가로 다섯 칸은 그대로다.")}
  <h3>새 프로세스가 생기면</h3>
  <div class="scroll"><table class="np"><thead><tr><th>생긴 일</th><th>지금 해야 하는 일</th><th>개선 후 해야 하는 일</th></tr></thead><tbody>{np}</tbody></table></div>
  <p class="res">늘어나는 것은 마스터 데이터의 행이다. 상태 코드와 전이 규칙은 늘지 않는다.</p>
</section>

<section class="pg" id="p5">
  <div class="pgh"><span class="pgn">5</span><div><span class="tag p">문제 ③</span> <span class="tag i">개선</span><h2>가려지는 보류 → 건별 보류와 게이트</h2><p>보류를 상태 값에서 떼어 낸다. 코일은 제 자리(작업·단계)를 그대로 갖고, 보류는 그 위에 건별로 붙는다.</p></div></div>
  {fig(dp.holds(),"같은 코일의 하루. 위는 지금, 아래는 개선 후.")}
  <h3>게이트: 보류가 막는 자리를 정한다</h3>
  <p class="sub">보류는 코일을 그 자리에 세우지 않는다. 보류마다 정해 둔 작업 앞에서만 막는다. 그 전까지는 일이 계속된다.</p>
  <div class="gates">
    <div><b>원자재 성분 미입력</b><p>지금: 제품 종합판정에서야 멈춤 (LA)</p><p>개선: 입고 때 걸고 <code>게이트 = 불출</code>. 투입 전에 해결하게 한다</p></div>
    <div><b>재질 시험중</b><p>지금: 종판보류 LD</p><p>개선: <code>게이트 = 출하지시</code>. 포장과 야드이송은 계속한다</p></div>
    <div><b>출하 보류</b><p>지금: N1에서만 걸 수 있음 (N3)</p><p>개선: 어느 작업에서나 걸고 <code>게이트 = 상차</code></p></div>
    <div><b>여신 보류</b><p>지금: 표현할 코드 없음</p><p>개선: <code>게이트 = 출문</code>. 상차까지는 진행한다</p></div>
  </div>
  <p class="res">보류를 걸어도 코일의 자리가 지워지지 않는다. 풀리면 하던 일이 그대로 이어진다.</p>
</section>

<section class="pg" id="p6">
  <div class="pgh"><span class="pgn">6</span><div><span class="tag p">문제 ④</span> <span class="tag i">개선</span><h2>프로그램 속의 흐름 → 데이터로 놓인 여정</h2><p>코일마다 거쳐 갈 작업의 줄(여정)을 갖는다. 다음에 어디로 가는지는 프로그램이 아니라 여정에 적혀 있다.</p></div></div>
  {fig(dp.journey())}
  <h3>예외는 세 가지 동작으로 처리한다</h3>
  {fig(dp.moves())}
  <p class="res">출구 없는 상태가 생기지 않는다. 여정의 마지막 작업이 끝나면 종료이고, 그 전에는 항상 다음 작업이 있다.</p>
</section>

<section class="pg" id="p7">
  <div class="pgh"><span class="pgn">7</span><div><span class="tag p">문제 ⑤</span> <span class="tag i">개선</span><h2>외워야 하는 코드 → 읽히는 화면</h2><p>진도는 글자가 아니라 여정 위의 위치로, 작업진행상태는 다섯 칸짜리 점으로 보인다. 아래는 코일 목록 화면의 예시다(코일번호는 가상).</p></div></div>
  <div class="scroll"><div class="mock"><div class="hd"><span>코일</span><span>형태</span><span>여정 (지나온 작업 · 지금 · 남은 작업)</span><span>지금 하는 일 · 단계</span><span>보류 · 표시</span><span>위치</span><span>옛 코드</span></div>{mock}</div></div>
  <div class="vs" style="margin-top:14px">
    <div class="side p"><span class="tag p">지금</span><h3>진도 글자는 얼마나 왔는지를 말해 주지 않는다</h3><p>진도 G는 "작업중"이지만 몇 번째 공정인지 모른다. 진도 화면과 작업진행상태 화면의 이름도 서로 다르다.</p></div>
    <div class="side i"><span class="tag i">개선</span><h3>진도가 실제 진도율이 된다</h3><p>여정 14칸 중 7번째처럼 위치가 숫자로 나온다. 작업별·단계별 체류 시간도 같은 데이터에서 나온다. 옛 코드는 이행 기간 동안 계산해서 함께 보여준다.</p></div>
  </div>
</section>

<section class="pg" id="p8">
  <div class="pgh"><span class="pgn">8</span><div><span class="tag p">문제</span> <span class="tag i">개선</span><h2>문제 대비 개선, 한눈에</h2></div></div>
  <div class="scroll"><table class="sum"><thead><tr><th>문제</th><th>지금</th><th></th><th>개선</th><th>개선 후</th></tr></thead><tbody>{summ}</tbody></table></div>
  <div class="kpis" style="max-width:none;margin-top:10px">
    <div class="kpi"><b>56 <span>→</span> 5</b><p>외워야 하는 상태 값. 다섯 단계는 늘지 않는다</p></div>
    <div class="kpi"><b>발번 <span>→</span> 0</b><p>새 공정, 새 절차, 새 검사항목, 새 장소에 필요한 새 상태 코드</p></div>
    <div class="kpi"><b>+{avail}</b><p>지금은 코드가 없어 보이지 않던 순간(포장 중, 상차 중, 판정 중 등)이 그냥 보인다</p></div>
  </div>
</section>

<section class="pg" id="p9">
  <div class="pgh"><span class="pgn">9</span><div><span class="tag i">조건과 결정</span><h2>이 구조가 성립하려면</h2><p>코드 대신 마스터 데이터가 중심이 되므로, 조건과 위험도 거기에 있다.</p></div></div>
  <div class="three">
    <div><h3>전제</h3><ul><li>작업과 여정 구간을 관리하는 기준정보 담당이 있어야 한다</li><li>모든 화면, 배치, 인터페이스가 상태를 직접 고치지 않고 이벤트를 보낸다</li><li>다섯 단계에 맞지 않는 일은 단계를 늘리지 않고 작업을 나눈다</li></ul></div>
    <div><h3>위험</h3><ul><li>현업이 쓰는 일의 이름과 작업 마스터가 어긋나면 화면이 낯설어진다. 작업 목록은 현업과 함께 정한다</li><li>옛 코드로 되돌려 보여주는 규칙이 단순 대응보다 많다. 이행 기간에 날마다 대조한다</li><li>여정 구간 템플릿이 틀리면 코일이 엉뚱한 작업으로 간다. 적용 전에 지난 이력으로 돌려 본다</li></ul></div>
    <div><h3>결정할 것</h3><ul><li>작업 목록 초안(입고·판정·공정·포장·출하 약 17종)의 확정</li><li>보류 종류별 기본 게이트</li><li>단계 전환을 일으키는 실적 이벤트(스케줄편성, 보급, 투입, 작업완료 등)의 표준</li><li>앞서 만든 스텝 24개 안을 화면 표시용 이름으로 남길지</li></ul></div>
  </div>
  <p class="cap" style="padding-top:14px">개선안의 작업 이름, 단계 이름, 게이트 값은 모두 제안이다. 공정 이름(산세, 냉연, 소둔)은 예시이고 실제 공정 코드를 쓴다. 코드별 대응과 근거 숫자는 도식 모음(coil-status-diagrams.html)과 docs/coil-status-journey-model.md에 있다.</p>
</section>

</main>
</body>
</html>'''
out=os.path.join(HERE,'..','..','coil-status-proposal.html')
open(out,'w',encoding='utf-8').write(page); print(len(page),"avail",avail)
