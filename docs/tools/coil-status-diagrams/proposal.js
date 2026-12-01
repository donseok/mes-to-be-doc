(function(){
  var PH={1:"대기",2:"편성",3:"준비",4:"진행",5:"마감"}, KIND={attr:"코일 정보",hold:"보류",ent:"연결"};
  var SAY={1:"차례가 됐습니다",2:"계획에 올랐습니다",3:"준비가 됐습니다",4:"하는 중입니다",5:"끝나서 뒤처리를 기다립니다"};
  var box=document.getElementById("detail"); if(!box) return;
  function el(t,c,x){var n=document.createElement(t); if(c) n.className=c; if(x!=null) n.textContent=x; return n;}
  function chip(cls,label,text){var s=el("span","chip "+cls); s.appendChild(el("i",null,label)); s.appendChild(document.createTextNode(text)); return s;}
  function show(c){
    var d=CONV[c]; if(!d) return;
    document.querySelectorAll(".lc.on").forEach(function(b){b.classList.remove("on");b.setAttribute("aria-pressed","false");});
    var b=document.getElementById("lc-"+c); if(b){b.classList.add("on");b.setAttribute("aria-pressed","true");}
    box.textContent="";
    box.appendChild(el("p","dl","지금의 코드"));
    var h=el("div","dh"); h.appendChild(el("b",null,c)); h.appendChild(el("span",null,d.n)); box.appendChild(h);
    box.appendChild(el("div","darrow","↓ 개선안에서는"));
    box.appendChild(chip("op","작업",d.o));
    if(d.p){ var s=chip("step","단계",d.p+" "+PH[d.p]); var ds=el("span","dots"); for(var i=0;i<5;i++) ds.appendChild(el("i",i<d.p?"on":"")); s.appendChild(ds); box.appendChild(s); }
    var holds=0;
    d.x.forEach(function(x){ if(x[0]==="hold") holds++; box.appendChild(chip(x[0],KIND[x[0]],x[1].replace(/^보류: /,""))); });
    box.appendChild(chip("attr","코일 정보","물품형태 = "+d.f));
    var say=d.p? (d.o.replace(/ \(예: 냉연\)/,"")+" "+SAY[d.p]) : "여정이 끝났습니다";
    if(holds) say+=". 보류가 "+holds+"건 걸려 있습니다"; else say+=".";
    box.appendChild(el("p","dn","읽는 법: "+say.replace(/\.\.$/,".")));
  }
  document.querySelectorAll(".lc").forEach(function(b){b.setAttribute("aria-pressed","false");b.addEventListener("click",function(){show(b.dataset.c);});});
  show("G1");
})();
