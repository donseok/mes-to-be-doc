"""coil-status-diagrams.html 생성기. 이 폴더에서 `python3 build.py`를 실행하면 ../../coil-status-diagrams.html을 다시 만든다.
도식은 diagrams.py, 모양은 style.css, 코드 변환기 동작은 app.js, 코드 56개의 대응 데이터는 이 파일의 C 목록에 있다."""
import sys, json, html, os
HERE=os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE); sys.path.insert(0,HERE)
import diagrams as d
e=html.escape
STEPS=[("RC10","입고예정"),("RC20","가입고"),("QC10","판정대상"),("ST10","재고 (충당대기)"),("PR10","불출대상"),("PR20","스케줄편성대상"),("PR30","보급대상"),("PR40","투입대상"),("PR45","입측인출대상"),("PR50","작업중"),("PR60","출측분기대상"),("PK10","포장대상"),("PK20","야드이송대상"),("SH10","출하지시대기"),("SH20","상차편성대기"),("SH30","차량대기"),("SH40","상차대기"),("SH50","출문대기"),("TR10","이송출고대기"),("TR20","외부 체류"),("TR30","이송입고대기"),("RT10","반납확정대상"),("RT20","반납인수대상"),("CL90","종료")]
A,Hd,En="attr","hold","ent"
C=[("A1","입고예정","RC10","원자재",[(A,"입고경로 = 구매")]),
("A2","선상통관","RC10","원자재",[(A,"통관상태 = 선상통관"),(A,"위치 = 선상")]),
("A3","불량","RC10","원자재",[(A,"품질판정 = 불합격"),(Hd,"보류: 품질 · 외관 · 불합격")]),
("A4","입고예정(CR-PLAN)","RC10","원자재·반제품",[(A,"입고경로 = CR-PLAN")]),
("A5","입고예정(외주가공)","RC10","반제품·제품",[(A,"입고경로 = 외주가공 회수")]),
("A6","판매대기","ST10","원자재",[(A,"용도 = 원자재판매")]),
("B1","원자재 외관 판정 대상","QC10","원자재",[(En,"판정요청 = 외관")]),
("B2","불량","QC10","원자재",[(En,"판정요청 = 외관"),(A,"품질판정 = 불합격"),(Hd,"보류: 품질 · 외관 · 불합격")]),
("B3","반품판정대상","QC10","원자재",[(En,"판정요청 = 반품 (외관 불량 원자재)")]),
("B4","판매용","ST10","원자재",[(A,"용도 = 원자재판매")]),
("C1","가입고","RC20","원자재",[]),
("C2","재고","ST10","원자재",[]),
("C3","반품판정대상","QC10","원자재",[(En,"판정요청 = 반품 (재고 원자재)")]),
("D1","불출대상","PR10","원자재·반제품",[(En,"작업지시 MO에 충당됨")]),
("E1","스케쥴편성 대상","PR20","원자재·반제품",[(A,"현공정 = MO의 다음 공정")]),
("F1","보급 대상","PR30","원자재·반제품",[(A,"현공정")]),
("G1","투입 대상","PR40","원자재·반제품",[(A,"위치 = 라인 입측")]),
("G2","작업 중","PR50","원자재·반제품",[(A,"위치 = 라인")]),
("G3","출측분기 대상","PR60","산출 코일",[(A,"위치 = 라인 출측")]),
("H1","부적합 입측인출 대상","PR45","원자재·반제품",[(En,"부적합 = 입측")]),
("H2","입측부적합판정 대상","QC10","원자재·반제품",[(En,"판정요청 = 부적합"),(En,"부적합 = 입측")]),
("H3","부적합 출측분기 대상","PR60","산출 코일",[(En,"부적합 = 출측")]),
("H4","출측부적합판정 대상","QC10","반제품·제품",[(En,"판정요청 = 부적합"),(En,"부적합 = 출측")]),
("I1","반품판정대상","QC10","제품",[(En,"판정요청 = 반품 (고객 반품, 추정)")]),
("J1","포장작업 대상","PK10","제품",[]),
("K1","제품야드이송 대상","PK20","제품",[]),
("L1","종합판정대기","QC10","제품",[(En,"판정요청 = 종합")]),
("L2","종합판정보류","QC10","제품",[(En,"판정요청 = 종합"),(Hd,"보류: 품질 (사유 상세 필수)")]),
("LA","종판보류_원자재성분미입력","QC10","제품",[(En,"판정요청 = 종합"),(Hd,"보류: 품질 · 성분 · 미입력 · 구매사양")]),
("LC","종판보류_원자재성분불합격","QC10","제품",[(En,"판정요청 = 종합"),(Hd,"보류: 품질 · 성분 · 불합격 · 구매사양")]),
("LD","종판보류_Coil재질 시험중","QC10","제품",[(En,"판정요청 = 종합"),(Hd,"보류: 품질 · 재질 · 시험중")]),
("LE","종판보류_Coil재질시편 미채취","QC10","제품",[(En,"판정요청 = 종합"),(Hd,"보류: 품질 · 재질 · 미채취")]),
("LF","종판보류_Coil재질 불합격","QC10","제품",[(En,"판정요청 = 종합"),(Hd,"보류: 품질 · 재질 · 불합격 · 사내기준(추정)")]),
("LH","종판보류_Coil칼라물성 미입력","QC10","제품",[(En,"판정요청 = 종합"),(Hd,"보류: 품질 · 칼라물성 · 미입력")]),
("LJ","종판보류_Coil칼라물성 불합격","QC10","제품",[(En,"판정요청 = 종합"),(Hd,"보류: 품질 · 칼라물성 · 불합격")]),
("LK","종판보류_Coil재질 불합격(할당)","QC10","제품",[(En,"판정요청 = 종합"),(Hd,"보류: 품질 · 재질 · 불합격 · 할당주문 기준")]),
("LL","종판보류_Coil재질 불합격(구매)","QC10","제품",[(En,"판정요청 = 종합"),(Hd,"보류: 품질 · 재질 · 불합격 · 구매사양")]),
("LW","종판보류_Coil폭 불합격","QC10","제품",[(En,"판정요청 = 종합"),(Hd,"보류: 품질 · 폭 · 불합격")]),
("M1","제품충당대기","ST10","제품",[(A,"품질판정 = 합격")]),
("N1","출하지시대기","SH10","제품",[(En,"출하 충당 주문")]),
("N2","보관매출 발생","SH10","제품",[(A,"매출상태 = 보관매출")]),
("N3","출하보류","SH10","제품",[(Hd,"보류: 출하 (사유 상세 필수)")]),
("P1","상차편성대기","SH20","제품",[(En,"출하지시")]),
("Q1","배차대기","SH30","제품",[(En,"배차 = 배차대기")]),
("R1","입문대기","SH30","제품",[(En,"배차 = 입문대기")]),
("R2","상차대기","SH40","제품",[(En,"배차 = 입문완료")]),
("S1","출문대기","SH50","제품",[(En,"배차 = 상차완료")]),
("T1","반납확정 대상","RT10","제품",[(En,"반납 = 요청")]),
("T2","반납인수 대상","RT20","제품",[(En,"반납 = 확정")]),
("U1","위탁임가공 출고대기","TR10","반제품·제품",[(A,"목적지 = 위탁가공처")]),
("U2","위탁임가공 출고완료","TR20","반제품·제품",[(A,"위치 = 위탁가공처")]),
("U3","위탁임가공 입고대기(제품)","TR30","제품",[(A,"출발지 = 위탁가공처"),(A,"물품형태 = 제품")]),
("U4","위탁임가공 입고대기(반제품)","TR30","반제품",[(A,"출발지 = 위탁가공처"),(A,"물품형태 = 반제품")]),
("W1","물류기지 입고대기","TR30","제품",[(A,"목적지 = 물류기지")]),
("W2","물류기지 출하대기","SH10","제품",[(A,"위치 = 물류기지")]),
("Z1","출하완료, 원자재불출, 스크랩","CL90","전체",[(A,"종료사유 = 출하 / 투입소진 / 스크랩")])]
assert len(C)==56
LEG=[("A2 선상통관","수입재에만 있는 통관이 모든 코일이 지나는 단계로 그려져 있다.","통관상태 속성. 스텝은 RC10 그대로"),
("A3 · A6 · B4 (B3 · C3)","들어가는 화살표만 있고 나오는 화살표가 없다. 불량·판매용 원자재가 어디로 가는지 그림에 없다.","판정 결과와 용도는 속성, 끝은 CL90 + 종료사유"),
("B3 · C3 반품판정대상","같은 뜻이 코드 둘이다. 마스터의 I1까지 셋이고, I1은 흐름도에 없다.","QC10 하나 + 판정 유형"),
("G2 작업 중이 두 번","투입 코일이 끝나고 산출 코일이 시작하는데 코드는 같은 G2다.","투입 코일 CL90(투입소진), 산출 코일 PR60, 모·자 코일 연결"),
("E1으로 돌아오는 고리 셋","다음 공정(G3), 부적합 판정 후(H2 · H4) 모두 E1이다. 몇 번째 공정인지 코드에 없다.","현공정 · 다음공정 속성"),
("H1 ~ H4","입측·출측 × 인출·판정이 코드 네 개로 곱해져 있다.","부적합 엔티티의 위치 + PR45 · QC10"),
("L2 · LA ~ LW","보류 사유 11개가 상태 코드다. 한 번에 하나만 저장된다.","보류 테이블 (코일 1 : 보류 N)"),
("N2 · N3 ↔ N1","갔다가 N1로 돌아온다. 단계가 아니라 얹힌 표시다.","매출상태 속성, 출하 보류"),
("Q1 · R1","코일이 아니라 차량의 상태다.","배차 엔티티. 코일은 SH30 한 단계"),
("U · T · W","본 흐름 어디서 갈라지고 어디로 돌아오는지 없다.","TR · RT 단계와 붙는 자리를 전이 테이블에 정의"),
("Z1","끝나는 이유 세 가지가 코드 하나다.","CL90 + 종료사유")]
EX=[("A2","선상통관","lraw",[("step","RC10 입고예정"),(A,"통관상태 = 선상통관"),(A,"위치 = 선상")]),
("U4","위탁임가공 입고대기(반제품)","lwht",[("step","TR30 이송입고대기"),(A,"위치 = 위탁가공처"),(A,"물품형태 = 반제품")]),
("LK","종판보류_Coil재질 불합격(할당)","lwht",[("step","QC10 판정대상"),(En,"판정요청 = 종합"),(Hd,"보류 = 품질 · 재질 · 불합격 · 할당주문")]),
("H3","부적합 출측분기 대상","lpnk",[("step","PR60 출측분기대상"),(En,"부적합 = 출측")]),
("N2","보관매출 발생","lwht",[("step","SH10 출하지시대기"),(A,"매출상태 = 보관매출")]),
("Z1","출하완료, 원자재불출, 스크랩","lwht",[("step","CL90 종료"),(A,"종료사유 = 출하 / 투입소진 / 스크랩")])]
KIND={"step":"진행상태","attr":"속성","hold":"보류","ent":"연결"}
def chip(t,x): return f'<span class="chip {t}"><i>{KIND[t]}</i>{e(x)}</span>'
ex_html="".join(f'<div class="ex"><div class="exl {cls}"><b>{c}</b><span>{e(n)}</span></div><div class="exa" aria-hidden="true"></div><div class="exr">{"".join(chip(t,x) for t,x in ch)}</div></div>' for c,n,cls,ch in EX)
leg_html="".join(f'<li><span class="pmh">{i+1}</span><div><b>{e(t)}</b><p>{e(p)}</p><p class="fix">To-Be → {e(f)}</p></div></li>' for i,(t,p,f) in enumerate(LEG))
by={}
for c in C: by.setdefault(c[2],[]).append(c[0])
map_html="".join(f'<div class="bk{" big" if len(by[s])>5 else ""}"><div class="bkh"><b>{s}</b><span>{e(n)}</span><em>{len(by[s])}</em></div><div class="bkc">{"".join(f"<button type=button class=lc data-c={c} id=lc-{c}>{c}</button>" for c in by[s])}</div></div>' for s,n in STEPS)
data=json.dumps({c[0]:{"n":c[1],"s":c[2],"sn":dict(STEPS)[c[2]],"f":c[3],"x":c[4]} for c in C},ensure_ascii=False)
ITEMS=[("성분 (원자재)",{"미입력":"LA","불합격":"LC"}),("재질",{"미채취":"LE","시험중":"LD","불합격":"LF · LK · LL"}),("칼라물성",{"미입력":"LH","불합격":"LJ"}),("폭",{"불합격":"LW"})]
RS=["미입력","미채취","시험중","불합격"]
mx="".join("<tr><th>"+e(it)+"</th>"+"".join(f'<td class="{"has" if r in m else "none"}">{m.get(r,"코드 없음")}</td>' for r in RS)+"</tr>" for it,m in ITEMS)
mx+='<tr class="newrow"><th>표면조도 <small>추가 예시</small></th>'+"".join('<td class="auto">자동</td>' for r in RS)+"</tr>"
used=set("ABCDEFGHIJKLMNPQRSTUWZ")
alpha="".join(f'<span class="al {"u" if ch in used else "f"}{" late" if ch=="I" else ""}">{ch}</span>' for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
seq="".join(f'<span class="sq{" new" if s=="PR45" else ""}">{s}</span>' for s in ["PR10","PR20","PR30","PR40","PR45","PR50","PR60"])
ea,eb=d.engine()
QA=[("G2가 두 번 나오는 것은 산출 코일이 새 번호로 시작한다는 뜻인가?","예. 투입 코일은 끝나고 산출 코일이 새 번호로 시작한다"),
("B3 · C3 반품판정은 불량 원자재를 공급사에 돌려보낼지 정하는 것인가?","예. 구매 반품 판정이다"),
("A6 판매대기 · B4 판매용은 원자재를 가공 없이 파는 것인가?","예. 원자재 판매이고 출하 흐름을 탄다"),
("현공정을 코일에 따로 저장하나?","아니오. 작업지시에서 찾는다"),
("T1 · T2 반납은 무엇이 어디로 돌아오는 것인가?","출하 후 고객이 인수를 거부한 코일"),
("M1은 주문에 충당되지 않은 제품만 거치나?","예. 주문재는 L1에서 N1로 바로 간다")]
qa="".join(f'<li><p class="q">{e(q)}</p><p class="as"><span>지금의 가정</span>{e(a)}</p></li>' for q,a in QA)
NAV=[("s1","현행 흐름"),("s2","섞인 축"),("s3","코일 하나"),("s4","To-Be 흐름"),("s5","56 → 24"),("s6","보류"),("s7","전이 엔진"),("s8","새 프로세스"),("s9","발번"),("s10","이행")]
nav="".join(f'<a href="#{i}">{n+1}. {e(t)}</a>' for n,(i,t) in enumerate(NAV))
css=open('style.css',encoding='utf-8').read(); js=open('app.js',encoding='utf-8').read()
def fig(svg,cap): return f'<figure><div class="scroll">{svg}</div><figcaption>{cap}</figcaption></figure>'
page=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>코일 상태 To-Be 도식</title>
<style>{css}</style>
</head>
<body>
<header class="top">
  <div class="wrap">
    <p class="eyebrow">MES 재구축 · 상세 7 도식</p>
    <h1>코일 진도 · 작업진행상태 To-Be</h1>
    <p class="lede">진행상태는 하나로 두고, 코드에 섞여 있던 나머지 정보는 속성과 보류로 꺼낸다.</p>
    <div class="kpis">
      <div class="kpi"><b>56 <span>→</span> 24</b><p>작업진행상태 코드가 스텝으로</p></div>
      <div class="kpi"><b>12 <span>→</span> 0</b><p>보류를 담던 상태 코드</p></div>
      <div class="kpi"><b>+0</b><p>새 공정 · 장소 · 검사항목에 필요한 새 상태 코드</p></div>
    </div>
    <div class="key"><span class="chip step"><i>진행상태</i>스텝 24개</span><span class="chip attr"><i>속성</i>10개 축</span><span class="chip hold"><i>보류</i>코일 1 : N</span><span class="chip ent"><i>연결</i>판정·부적합·배차·이송</span><span class="note">이 네 가지 색은 아래 모든 도식에서 같은 뜻이다.</span></div>
  </div>
</header>
<nav class="toc" aria-label="도식 목록"><div class="wrap">{nav}</div></nav>
<main class="wrap">

<section id="s1">
  <h2><span>1</span>현행 작업진행상태 흐름과 문제 지점</h2>
  <p class="sub">현업 Flow 흐름도를 같은 색으로 옮겼다. 캡처에 없는 화살표는 그리지 않았다. 빨간 번호가 문제 지점이다.</p>
  {fig(d.asis(),"파랑 원자재 · 초록 갈래와 불출 · 분홍 공정 · 흰색 제품과 출하. 분홍 화살표는 공정 구간의 흐름과 되돌아가는 고리다.")}
  <ol class="legend">{leg_html}</ol>
</section>

<section id="s2">
  <h2><span>2</span>코드 하나에 섞인 것을 풀면</h2>
  <p class="sub">왼쪽은 레거시 코드 하나, 오른쪽은 To-Be에서 그 정보가 가는 곳이다.</p>
  <div class="exgrid">{ex_html}</div>
</section>

<section id="s3">
  <h2><span>3</span>To-Be에서 코일 하나가 가지는 것</h2>
  <p class="sub">레거시는 아래 전부를 WK_PRG_STS 두 글자에 담았다.</p>
  {fig(d.anatomy(),"진행상태는 하나뿐이고, 속성·보류·연결 엔티티는 진행상태와 따로 바뀐다. 모든 변경은 이벤트 이력으로 남는다.")}
</section>

<section id="s4">
  <h2><span>4</span>To-Be 진행 흐름</h2>
  <p class="sub">단계 9개(RC · QC · ST · PR · PK · SH · TR · RT · CL), 스텝 24개. 점선으로 달린 칩은 스텝을 바꾸지 않고 코일에 얹히는 값이며, 칩 아래 줄은 그 정보가 들어 있던 레거시 코드다.</p>
  {fig(d.tobe(),"입고 순서는 흐름도대로 입고예정 → 외관판정 → 가입고 → 재고다. 분홍 화살표는 되돌아가는 고리.")}
  <h3>갈래가 본 흐름에 붙는 자리</h3>
  {fig(d.branches(),"테두리만 있는 상자는 본 흐름의 스텝이다. 같은 스텝(TR10 · TR30 · QC10)을 여러 갈래가 함께 쓰고, 갈래마다 다른 것은 위치와 판정 유형이다.")}
</section>

<section id="s5">
  <h2><span>5</span>작업진행상태 56개가 가는 곳</h2>
  <p class="sub">스텝 24칸에 레거시 코드를 담았다. 코드를 누르면 To-Be에서 어떻게 표현되는지 보인다.</p>
  <div class="mapwrap">
    <div class="map">{map_html}</div>
    <aside class="detail" id="detail" aria-live="polite"></aside>
  </div>
</section>

<section id="s6">
  <h2><span>6</span>보류: 동시에 여러 건, 사유는 조합</h2>
  <p class="sub">레거시는 검사항목과 결과의 조합마다 코드를 발번했다. To-Be는 검사항목 한 행을 넣으면 네 칸이 모두 생긴다.</p>
  <div class="scroll"><table class="mx"><thead><tr><th>검사항목 ＼ 결과</th><th>미입력</th><th>미채취</th><th>시험중</th><th>불합격</th></tr></thead><tbody>{mx}</tbody></table></div>
  <p class="cap">노랑 = 레거시가 코드를 발번한 칸. 회색 = 지금은 표현할 코드가 없는 칸. 재질 불합격은 판정 기준(사내 · 할당주문 · 구매사양)에 따라 코드가 셋이다.</p>
  {fig(d.timeline(),"예시 코일. 07:00~10:00에는 보류가 두 건이지만 레거시 값은 하나만 저장한다.")}
</section>

<section id="s7">
  <h2><span>7</span>상태가 바뀌는 길</h2>
  <p class="sub">프로그램이 상태를 직접 고치지 않고, 이벤트를 전이 엔진에 보낸다.</p>
  <div class="two">{fig(ea,"지금")}{fig(eb,"To-Be")}</div>
</section>

<section id="s8">
  <h2><span>8</span>새 프로세스가 생기면 무엇을 추가하나</h2>
  <p class="sub">위에서부터 묻는다. 일곱 가지 중 새 상태 코드가 필요한 것은 하나뿐이다.</p>
  {fig(d.ladder(),"초록은 마스터 데이터 추가로 끝나는 경우, 주황은 새 스텝을 발번하는 경우.")}
</section>

<section id="s9">
  <h2><span>9</span>코드 발번</h2>
  <div class="two">
    <div class="card"><h3>레거시 진도코드: 26글자 중 22개 사용</h3><div class="alpha">{alpha}</div><p class="cap">I는 알파벳으로 H와 J 사이지만 순차는 22로 Z 뒤에 붙었다. 남은 O · V · X · Y 중 O는 숫자 0과 헷갈린다.</p></div>
    <div class="card"><h3>To-Be 스텝: 10 단위, 사이에 넣을 때 5 단위</h3><div class="seq">{seq}</div><div class="anat"><span class="stg">PR</span><span class="stp">30</span><div><p><b>PR</b> 단계 (영문 2자)</p><p><b>30</b> 스텝 (숫자 2자리)</p></div></div><p class="cap">순서는 코드가 아니라 정렬 컬럼이 가진다. 한 번 쓴 코드는 다른 뜻으로 다시 쓰지 않는다. 뜻은 스텝 마스터 한 곳에 두고, 화면별 이름은 표시명으로 바꾼다.</p></div>
  </div>
</section>

<section id="s10">
  <h2><span>10</span>이행 3단계와 확인할 질문</h2>
  <ol class="phases"><li><b>1 기록</b><p>전이는 모두 허용하고 위반만 기록한다 (가동 후 2~4주)</p></li><li><b>2 경고</b><p>위반이면 사유를 받고 허용한다</p></li><li class="on"><b>3 차단</b><p>위반은 거부한다. 권한자의 강제 전이만 허용</p></li></ol>
  <h3>확인할 질문</h3>
  <p class="sub">아래 가정으로 도식을 그렸다. 답이 다르면 해당 도식이 바뀐다.</p>
  <ol class="qa">{qa}</ol>
</section>

</main>
<footer class="wrap foot">근거: 코드 마스터 두 개(진도코드 36행, 작업진행상태 86행)와 현업 Flow 흐름도 캡처. To-Be의 코드명과 값은 모두 제안이다. 본문은 docs/coil-status-tobe.md, 코드별 매핑은 docs/coil-status-mapping.md.</footer>
<script>const CODES={data};
{js}</script>
</body>
</html>'''
out=os.path.join(HERE,'..','..','coil-status-diagrams.html')
open(out,'w',encoding='utf-8').write(page); print(len(page))
