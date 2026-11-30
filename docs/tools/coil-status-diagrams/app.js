(function(){
  var KIND={attr:"속성",hold:"보류",ent:"연결"};
  var box=document.getElementById("detail"); if(!box) return;
  function show(c){
    var d=CODES[c]; if(!d) return;
    document.querySelectorAll(".lc.on").forEach(function(b){b.classList.remove("on");b.setAttribute("aria-pressed","false");});
    var b=document.getElementById("lc-"+c); if(b){b.classList.add("on");b.setAttribute("aria-pressed","true");}
    box.textContent="";
    function el(t,cls,txt){var n=document.createElement(t); if(cls) n.className=cls; if(txt!=null) n.textContent=txt; return n;}
    box.appendChild(el("p","dl","레거시 코드"));
    var h=el("div","dh"); h.appendChild(el("b",null,c)); h.appendChild(el("span",null,d.n)); box.appendChild(h);
    box.appendChild(el("div","darrow","↓ To-Be"));
    var s=el("span","chip step"); s.appendChild(el("i",null,"진행상태")); s.appendChild(document.createTextNode(d.s+" "+d.sn)); box.appendChild(s);
    var f=el("span","chip attr"); f.appendChild(el("i",null,"속성")); f.appendChild(document.createTextNode("물품형태 = "+d.f)); box.appendChild(f);
    d.x.forEach(function(x){var k=el("span","chip "+x[0]); k.appendChild(el("i",null,KIND[x[0]])); k.appendChild(document.createTextNode(x[1])); box.appendChild(k);});
    if(!d.x.length) box.appendChild(el("p","dn","다른 축은 기본값 그대로다."));
  }
  document.querySelectorAll(".lc").forEach(function(b){b.setAttribute("aria-pressed","false");b.addEventListener("click",function(){show(b.dataset.c);});});
  show("LK");
})();
