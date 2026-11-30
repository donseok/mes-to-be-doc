"""coil-status-diagrams.html 생성기. 이 폴더에서 `python3 build.py`를 실행하면 ../../coil-status-diagrams.html을 다시 만든다.
도식은 diagrams.py, 모양은 style.css, 코드 변환기 동작은 app.js, 코드 56개의 대응 데이터는 이 파일의 C 목록에 있다."""
import sys, json, html, os
HERE=os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE); sys.path.insert(0,HERE)
import diagrams as d
import diagrams_asis as da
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
NAVA=[("s1","현행 흐름"),("a2","숫자로 본 현행"),("a3","섞인 정보"),("a4","출구 없는 상태"),("a5","계층과 이름"),("a6","카테고리 복사"),("a7","보류 자리"),("a8","답 못 하는 질문"),("a9","원인과 영향")]
NAVB=[("s2","섞인 축 풀기"),("s3","코일 하나"),("s4","To-Be 흐름"),("s5","56 → 24"),("s6","보류"),("s7","전이 엔진"),("s8","새 프로세스"),("s9","발번"),("s10","이행")]
nav='<b>As-Is</b>'+"".join(f'<a href="#{i}">A{n+1} {e(t)}</a>' for n,(i,t) in enumerate(NAVA))+'<b>To-Be</b>'+"".join(f'<a href="#{i}">B{n+1} {e(t)}</a>' for n,(i,t) in enumerate(NAVB))
PAIRS=[("D","원자재 작업대기","D1","불출대상"),("E","지시대기","E1","스케쥴편성 대상"),("F","작업대기","F1","보급 대상"),("I","반품 판정대기","I1","반품판정대상"),("J","포장작업대기","J1","포장작업 대상"),("K","제품 입고대기","K1","제품야드이송 대상"),("M","제품 충당대기","M1","제품충당대기"),("P","상차편성대기","P1","상차편성대기"),("Q","배차대기","Q1","배차대기"),("S","출문대기","S1","출문대기"),("Z","출하완료, 원자재불출완료","Z1","출하완료,원자재불출,스크랩")]
def same(a,b): return "같음" if a==b else ("띄어쓰기만 다름" if a.replace(" ","")==b.replace(" ","") else "다름")
pairs="".join(f'<tr class="{ {"같음":"ok","띄어쓰기만 다름":"mid","다름":"bad"}[same(a,b)] }"><td><b>{p}</b> {e(a)}</td><td><b>{w}</b> {e(b)}</td><td>{same(a,b)}</td></tr>' for p,a,w,b in PAIRS)
UNANS=[("이 코일은 원자재인가, 반제품인가?","공정 구간(E~H) 코드는 물품형태를 가르지 않는다. 반제품을 말하는 코드는 U4 하나다.","자료"),
("지금 몇 번째, 어느 공정인가?","작업 중은 G2 하나이고, 세 고리가 모두 E1로 돌아온다.","흐름도"),
("보류가 몇 건이고 무엇 무엇인가?","상태 값이 하나라서 사유도 하나다.","자료"),
("보류가 풀리면 어디로 돌아가나?","보류를 걸 때 원래 진도가 지워진다. 흐름도에 돌아가는 화살표가 있는 것은 N3뿐이다.","흐름도"),
("팔린 코일인가, 우리 재고인가?","보관매출(N2)은 N1로 돌아가면 흔적이 없다. 상차편성(P1) 뒤에는 구분할 수 없다.","흐름도 + 추정"),
("지금 어디에 있나?","장소를 말하는 코드는 A2 · U · W 일곱 개뿐이다. 물류기지 코일이 P1로 가면 물류기지에 있다는 사실이 사라진다.","자료 + 추정"),
("수입재 통관이 끝났나?","A2를 지나면 통관 정보가 코드에 남지 않는다.","자료"),
("왜 끝났나?","Z1 하나에 출하, 원자재불출, 스크랩이 함께 있다.","자료"),
("언제부터 이 상태였고 누가 바꿨나?","마스터에는 코드와 이름뿐이다. 상태 컬럼을 덮어쓰는 구조라면 이력이 남지 않는다.","추정")]
unans="".join(f'<tr><td>{e(q)}</td><td>{e(w)}</td><td><span class="ev">{e(v)}</span></td></tr>' for q,w,v in UNANS)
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
<div class="part" id="partA"><b>A</b><div><h2>현행(As-Is) 문제 분석</h2><p>코드 마스터 두 개(진도코드 36행, 작업진행상태 85행)와 현업 흐름도에서 센 것이다.</p></div></div>

<section id="s1">
  <h2><span>A1</span>현행 작업진행상태 흐름과 문제 지점</h2>
  <p class="sub">현업 Flow 흐름도를 같은 색으로 옮겼다. 캡처에 없는 화살표는 그리지 않았다. 빨간 번호가 문제 지점이다.</p>
  {fig(d.asis(),"파랑 원자재 · 초록 갈래와 불출 · 분홍 공정 · 흰색 제품과 출하. 분홍 화살표는 공정 구간의 흐름과 되돌아가는 고리다.")}
  <ol class="legend">{leg_html}</ol>
</section>

<section id="a2">
  <h2><span>A2</span>숫자로 본 현행</h2>
  <p class="sub">아래 여섯 숫자가 뒤따르는 도식 A3~A7의 요약이다.</p>
  <div class="stats">
    <div class="stat"><b>18<i>/56</i></b><p>진행 단계만 담은 코드. 나머지 38개(68%)는 다른 정보가 섞여 있다 <a href="#a3">A3</a></p></div>
    <div class="stat"><b>21<i>/55</i></b><p>흐름도에서 출구가 없는 코드 (38%) <a href="#a4">A4</a></p></div>
    <div class="stat"><b>11<i>/22</i></b><p>하위 코드가 1개뿐인 진도. L 하나에는 12개가 몰려 있다 <a href="#a5">A5</a></p></div>
    <div class="stat"><b>3<i>/11</i></b><p>뜻이 같은 진도·작업진행상태 쌍 가운데 이름이 같은 것 <a href="#a5">A5</a></p></div>
    <div class="stat"><b>4<i>/43</i></b><p>카테고리 복사 행 가운데 이름이 달라진 것. 순차가 채워진 것은 공통 56개 중 1개 <a href="#a6">A6</a></p></div>
    <div class="stat"><b>2<i>/18</i></b><p>보류를 걸 수 있는 진도 (L, N) <a href="#a7">A7</a></p></div>
  </div>
</section>

<section id="a3">
  <h2><span>A3</span>코드 56개에 섞인 정보</h2>
  <p class="sub">세로줄 하나가 작업진행상태 코드 하나다(위 글자가 진도, 아래 글자가 둘째 자리). 가로줄은 그 코드가 담고 있는 정보의 종류다. 맨 윗줄에만 칸이 있는 코드가 진행 단계만 말하는 코드다.</p>
  {fig(da.axis_matrix(),"칸의 색은 To-Be에서 그 정보가 가는 곳이다: 초록 진행상태 · 파랑 속성 · 노랑 보류 · 보라 연결 엔티티. 한 코드가 두 줄에 걸친 경우(A2, H1~H4, LK, LL, U3, U4)는 축 두 개를 한꺼번에 담고 있다.")}
  <div class="notes">
    <div><b>L 구간이 가장 짙다.</b><p>L 아래 12개 중 11개가 보류이고, 진행 단계를 말하는 것은 L1 하나다.</p></div>
    <div><b>축이 곱해지는 자리가 발번 압력이다.</b><p>H1~H4는 입측·출측 × 인출·판정, U3·U4는 장소 × 물품형태다. 값이 하나 늘면 코드가 여러 개 는다.</p></div>
    <div><b>같은 축이 여러 진도에 흩어져 있다.</b><p>판정 유형은 B · C · H · I · L에, 장소는 A · U · W에 있다. "판정 대기 전체"를 보려면 코드 7개를 알아야 한다.</p></div>
  </div>
</section>

<section id="a4">
  <h2><span>A4</span>출구와 입구가 없는 상태</h2>
  <p class="sub">흐름도의 55개 코드 가운데 21개는 나가는 화살표가 없고, 3개 갈래는 들어오는 화살표가 없다. 그 전이는 프로그램 안에만 있다.</p>
  {fig(da.deadends(),"빨간 점선은 흐름도에 그려져 있지 않은 연결이다. 오른쪽은 To-Be 전이 테이블이 그 질문에 주는 답이다.")}
</section>

<section id="a5">
  <h2><span>A5</span>계층과 이름</h2>
  <p class="sub">진도와 작업진행상태를 두 단계로 나눈 구조가 실제로는 어떻게 쓰이고 있는지, 이름이 무엇을 말하는지 세어 봤다.</p>
  <div class="two">{fig(da.hier(),"진도코드별 작업진행상태 개수")}{fig(da.naming(),"작업진행상태 이름 56개의 종류")}</div>
  <h3>뜻이 같은 11쌍의 이름</h3>
  <p class="sub">하위 코드가 하나뿐인 진도는 작업진행상태와 같은 것을 가리킨다. 그런데 이름이 같은 것은 세 쌍이다.</p>
  <div class="scroll tbl"><table class="cmp"><thead><tr><th>진도코드</th><th>작업진행상태</th><th>이름</th></tr></thead><tbody>{pairs}</tbody></table></div>
  <p class="cap">D는 "작업대기"인데 D1은 "불출대상", K는 "제품 입고대기"인데 K1은 "제품야드이송 대상"이다. 같은 코일을 두고 진도 화면과 작업진행상태 화면이 다른 말을 한다. 띄어쓰기도 섞여 있다("대상·대기" 앞을 띈 이름 13개, 붙인 이름 16개).</p>
</section>

<section id="a6">
  <h2><span>A6</span>카테고리별 행 복사</h2>
  <p class="sub">같은 코드를 카테고리마다 다시 넣는다. 진도코드 36행 중 14행, 작업진행상태 85행 중 29행이 복사본이다.</p>
  {fig(da.catmatrix(),"파란 칸 = 그 카테고리에 행이 있음. 빨간 칸 = 공통(SZ0000)과 이름이 다른 행.")}
  <div class="notes">
    <div><b>두 코드의 카테고리 구성이 다르다.</b><p>SJ0001은 진도코드에만, SO0000 · SZ6001은 작업진행상태에만 있다. 같은 화면이 두 코드를 같은 범위로 볼 수 없다.</p></div>
    <div><b>복사 범위에 규칙이 없다.</b><p>외주공정에는 H2(입측 부적합 판정)는 있는데 H1(입측 인출)은 없고, U4(반제품)는 있는데 U3(제품)은 없다.</p></div>
    <div><b>복사하면서 이름이 달라졌다.</b><p>진도 L은 "제품 종합판정"과 "종합판정 보류", Z는 "출하완료, 원자재불출완료"와 "출하완료". 작업진행상태 E1은 "스케쥴편성 대상"과 "지시대기", Z1은 스크랩 포함 여부가 다르다.</p></div>
  </div>
  <h3>순차 컬럼</h3>
  <div class="scroll tbl"><table class="cmp"><thead><tr><th>카테고리</th><th>순차가 채워진 행</th><th>매기는 방식</th></tr></thead><tbody>
  <tr><td>진도 SZ0000 공통</td><td>22 / 22</td><td>업무 순서. I만 22로 Z(21) 뒤</td></tr>
  <tr><td>진도 SJ0001 · SA0001</td><td>14 / 14</td><td>카테고리 안에서 1부터 다시</td></tr>
  <tr class="bad"><td>작업진행상태 SZ0000 공통</td><td>1 / 56</td><td>Z1(37)만 있음</td></tr>
  <tr class="bad"><td>작업진행상태 SA0001</td><td>7 / 10</td><td>19~28, 업무 순서와 반대 (E1 = 28, J1 = 19)</td></tr>
  <tr class="mid"><td>작업진행상태 SO0000</td><td>5 / 5</td><td>U4와 H2가 둘 다 4</td></tr>
  <tr class="bad"><td>작업진행상태 SZ6001</td><td>0 / 14</td><td>없음</td></tr></tbody></table></div>
  <p class="cap">순차로 정렬할 수 없으니 화면은 코드값 순서에 기대게 되고, 그것이 다시 "코드에 순서를 담아야 한다"는 압력이 된다.</p>
</section>

<section id="a7">
  <h2><span>A7</span>보류를 걸 수 있는 자리</h2>
  <p class="sub">보류를 뜻하는 코드는 L 아래 11개와 N3뿐이다. 다른 단계에서 생긴 문제는 코드로 멈출 수 없다.</p>
  {fig(da.holdmap(),"노란 상자가 보류 코드가 있는 진도다. 다른 단계에 별도의 보류 표시가 있는지는 확인이 필요하다.")}
</section>

<section id="a8">
  <h2><span>A8</span>코드만으로 답할 수 없는 질문</h2>
  <p class="sub">현장과 관리자가 코일 한 개를 두고 묻는 질문 가운데, 진도와 작업진행상태로는 답이 나오지 않는 것들이다.</p>
  <div class="scroll tbl"><table class="cmp wide"><thead><tr><th>질문</th><th>답할 수 없는 이유</th><th>근거</th></tr></thead><tbody>{unans}</tbody></table></div>
</section>

<section id="a9">
  <h2><span>A9</span>원인과 영향</h2>
  <p class="sub">위에서 센 증상은 네 가지 구조에서 나온다. To-Be의 설계 원칙은 이 네 가지를 하나씩 뒤집은 것이다.</p>
  {fig(da.causes(),"왼쪽 원인 하나를 고치지 않으면 가운데 증상은 코드를 정리해도 다시 생긴다.")}
</section>

<div class="part" id="partB"><b>B</b><div><h2>To-Be 설계</h2><p>진행상태는 하나로 두고, 나머지 정보는 속성·보류·연결 엔티티로 꺼낸다.</p></div></div>

<section id="s2">
  <h2><span>B1</span>코드 하나에 섞인 것을 풀면</h2>
  <p class="sub">왼쪽은 레거시 코드 하나, 오른쪽은 To-Be에서 그 정보가 가는 곳이다.</p>
  <div class="exgrid">{ex_html}</div>
</section>

<section id="s3">
  <h2><span>B2</span>To-Be에서 코일 하나가 가지는 것</h2>
  <p class="sub">레거시는 아래 전부를 WK_PRG_STS 두 글자에 담았다.</p>
  {fig(d.anatomy(),"진행상태는 하나뿐이고, 속성·보류·연결 엔티티는 진행상태와 따로 바뀐다. 모든 변경은 이벤트 이력으로 남는다.")}
</section>

<section id="s4">
  <h2><span>B3</span>To-Be 진행 흐름</h2>
  <p class="sub">단계 9개(RC · QC · ST · PR · PK · SH · TR · RT · CL), 스텝 24개. 점선으로 달린 칩은 스텝을 바꾸지 않고 코일에 얹히는 값이며, 칩 아래 줄은 그 정보가 들어 있던 레거시 코드다.</p>
  {fig(d.tobe(),"입고 순서는 흐름도대로 입고예정 → 외관판정 → 가입고 → 재고다. 분홍 화살표는 되돌아가는 고리.")}
  <h3>갈래가 본 흐름에 붙는 자리</h3>
  {fig(d.branches(),"테두리만 있는 상자는 본 흐름의 스텝이다. 같은 스텝(TR10 · TR30 · QC10)을 여러 갈래가 함께 쓰고, 갈래마다 다른 것은 위치와 판정 유형이다.")}
</section>

<section id="s5">
  <h2><span>B4</span>작업진행상태 56개가 가는 곳</h2>
  <p class="sub">스텝 24칸에 레거시 코드를 담았다. 코드를 누르면 To-Be에서 어떻게 표현되는지 보인다.</p>
  <div class="mapwrap">
    <div class="map">{map_html}</div>
    <aside class="detail" id="detail" aria-live="polite"></aside>
  </div>
</section>

<section id="s6">
  <h2><span>B5</span>보류: 동시에 여러 건, 사유는 조합</h2>
  <p class="sub">레거시는 검사항목과 결과의 조합마다 코드를 발번했다. To-Be는 검사항목 한 행을 넣으면 네 칸이 모두 생긴다.</p>
  <div class="scroll"><table class="mx"><thead><tr><th>검사항목 ＼ 결과</th><th>미입력</th><th>미채취</th><th>시험중</th><th>불합격</th></tr></thead><tbody>{mx}</tbody></table></div>
  <p class="cap">노랑 = 레거시가 코드를 발번한 칸. 회색 = 지금은 표현할 코드가 없는 칸. 재질 불합격은 판정 기준(사내 · 할당주문 · 구매사양)에 따라 코드가 셋이다.</p>
  {fig(d.timeline(),"예시 코일. 07:00~10:00에는 보류가 두 건이지만 레거시 값은 하나만 저장한다.")}
</section>

<section id="s7">
  <h2><span>B6</span>상태가 바뀌는 길</h2>
  <p class="sub">프로그램이 상태를 직접 고치지 않고, 이벤트를 전이 엔진에 보낸다.</p>
  <div class="two">{fig(ea,"지금")}{fig(eb,"To-Be")}</div>
</section>

<section id="s8">
  <h2><span>B7</span>새 프로세스가 생기면 무엇을 추가하나</h2>
  <p class="sub">위에서부터 묻는다. 일곱 가지 중 새 상태 코드가 필요한 것은 하나뿐이다.</p>
  {fig(d.ladder(),"초록은 마스터 데이터 추가로 끝나는 경우, 주황은 새 스텝을 발번하는 경우.")}
</section>

<section id="s9">
  <h2><span>B8</span>코드 발번</h2>
  <div class="two">
    <div class="card"><h3>레거시 진도코드: 26글자 중 22개 사용</h3><div class="alpha">{alpha}</div><p class="cap">I는 알파벳으로 H와 J 사이지만 순차는 22로 Z 뒤에 붙었다. 남은 O · V · X · Y 중 O는 숫자 0과 헷갈린다.</p></div>
    <div class="card"><h3>To-Be 스텝: 10 단위, 사이에 넣을 때 5 단위</h3><div class="seq">{seq}</div><div class="anat"><span class="stg">PR</span><span class="stp">30</span><div><p><b>PR</b> 단계 (영문 2자)</p><p><b>30</b> 스텝 (숫자 2자리)</p></div></div><p class="cap">순서는 코드가 아니라 정렬 컬럼이 가진다. 한 번 쓴 코드는 다른 뜻으로 다시 쓰지 않는다. 뜻은 스텝 마스터 한 곳에 두고, 화면별 이름은 표시명으로 바꾼다.</p></div>
  </div>
</section>

<section id="s10">
  <h2><span>B9</span>이행 3단계와 확인할 질문</h2>
  <ol class="phases"><li><b>1 기록</b><p>전이는 모두 허용하고 위반만 기록한다 (가동 후 2~4주)</p></li><li><b>2 경고</b><p>위반이면 사유를 받고 허용한다</p></li><li class="on"><b>3 차단</b><p>위반은 거부한다. 권한자의 강제 전이만 허용</p></li></ol>
  <h3>확인할 질문</h3>
  <p class="sub">아래 가정으로 도식을 그렸다. 답이 다르면 해당 도식이 바뀐다.</p>
  <ol class="qa">{qa}</ol>
</section>

</main>
<footer class="wrap foot">근거: 코드 마스터 두 개(진도코드 36행, 작업진행상태 85행)와 현업 Flow 흐름도 캡처. To-Be의 코드명과 값은 모두 제안이다. 본문은 docs/coil-status-tobe.md, 코드별 매핑은 docs/coil-status-mapping.md.</footer>
<script>const CODES={data};
{js}</script>
</body>
</html>'''
out=os.path.join(HERE,'..','..','coil-status-diagrams.html')
open(out,'w',encoding='utf-8').write(page); print(len(page))
