#!/usr/bin/env python3
"""ckp · Destaques com caneta (28/11/2026). Idempotente: pode rodar de novo sem duplicar nada.

Uso:  python3 ferramentas/destaques-ckp.py   (a partir da raiz do repositório Pages)
Em periodos/primeiro|sexto|oitavo/index.html:
 - grifo único "Destaque" (some "Cai na prova" e "Não entendi"; grifos antigos migram para Destaque,
   a cor antiga fica guardada em g.o, nada é apagado);
 - caneta (pointerType === "pen") grifa sozinha ao passar sobre o texto; dedo e mouse continuam como eram;
 - em cada matéria, uma apostila nova "Destaques" (#<matéria>/destaques) com cada trecho clicável,
   que volta ao ponto exato da apostila de origem; guarda tudo no aparelho (localStorage, offline);
 - impressão: a apostila de Destaques imprime só texto em cinza (v145).
Rodar depois de design-ckp.py / impressao-ckp.py (a ordem não importa, os blocos são independentes).
"""
import re, sys, pathlib

RAIZ = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()

def sub1(t, a, b, nome):
    """Troca a por b uma única vez; se b já está lá, não faz nada."""
    if b in t:
        return t
    assert t.count(a) == 1, f"âncora '{nome}' aparece {t.count(a)}x"
    return t.replace(a, b, 1)

# ---------------------------------------------------------------- script principal (home, rota, página Destaques)
MAIN_JS = r"""/*dest:js*/
function cidDe(u){const s=String(u||""),i=s.indexOf("#"),h=decodeURIComponent(i>=0?s.slice(i+1):s);
  let m=/^([\w-]+)\/(?:resumos|fontes|guia|destaques)/.exec(h);if(m)return m[1];
  m=/^\/a\/([^/]+)/.exec(h);if(m){const c=P.cat.find(c=>c.secs.some(s=>s.id===m[1]));return c?c.id:""}return ""}
function gfLer(){try{return JSON.parse(localStorage.getItem("medasp-grifos")||"[]")}catch(e){return[]}}
function gfDoPeriodo(){return gfLer().filter(g=>!g.pd||g.pd===P.id)}
const gfDaMateria=cid=>gfDoPeriodo().filter(g=>cidDe(g.url)===cid);
function gfHash(g){const u=String(g.url||""),i=u.indexOf("#");return i>=0?u.slice(i):"#"}
function gfPos(g){const m=/resumos\/(\d+)(?:\/(\d+))?/.exec(decodeURIComponent(gfHash(g)));return [m?+m[1]:0,m&&m[2]?+m[2]:0]}
function destaques(cid){document.body.classList.remove("bookmode");onkey=null;onresize=null;CUR={deck:null,tot:0};
  const c=CAT(cid);if(!c)return home();
  const L=gfDaMateria(cid).sort((a,b)=>{const x=gfPos(a),y=gfPos(b);return (x[0]-y[0])||(x[1]-y[1])||((a.bi||0)-(b.bi||0))||((a.d||0)-(b.d||0))});
  document.title="Destaques · "+c.nome+" · Caro-Kann Med";
  let h=`<header class="head"><span class="kick">${esc(c.nome)} · ${esc(c.av)} · destaques</span><h1>Destaques</h1><p class="sub">${L.length?`${L.length} ${L.length===1?"trecho grifado":"trechos grifados"} em ${esc(c.nome)}, na ordem das apostilas. Toque num trecho para voltar ao ponto exato do texto.`:"Tudo o que você grifar em "+esc(c.nome)+" aparece aqui, na ordem das apostilas."}</p><div class="modo" role="group" aria-label="Destaques"></div></header><article class="dst" data-dst>`;
  if(!L.length)h+=`<p class="note">Nada grifado aqui ainda. Em tablet, passe a caneta sobre o texto de uma apostila e o trecho vai direto para esta página. Com o dedo ou o mouse, selecione o trecho e toque em Destacar.</p>`;
  else h+=`<p><button type="button" class="btn2" data-dst-cp>Copiar tudo</button></p>`;
  let ult=-1,se=null;
  for(const g of L){const bi=gfPos(g)[0];
    if(bi!==ult){ult=bi;se=null;const s=c.secs[bi];h+=`<div class="gf-ap">${esc(s?strip(s.t):(g.ti||"Apostila"))}</div>`}
    if(g.se&&g.se!==se){se=g.se;h+=`<div class="gf-sec">${esc(se)}</div>`}
    h+=`<div class="gf-it"><a class="${g.c||"y"}" href="${esc(gfHash(g))}" data-gf-ir="${esc(g.id)}">${esc(String(g.t).trim())}${g.n?`<small>✎ ${esc(g.n)}</small>`:""}</a><button type="button" data-dst-del="${esc(g.id)}" aria-label="Apagar destaque">×</button></div>`}
  h+=`</article><nav class="pager"><a href="#"><span class="k">← Voltar</span><span>Apostilas de ${esc(c.nome)}</span></a></nav>`;
  app.innerHTML=h;window.scrollTo(0,0)}
document.addEventListener("click",e=>{
  const d=e.target.closest("[data-dst-del]");
  if(d){const id=d.dataset.dstDel;if(window.__gf)window.__gf.del(id);else{try{localStorage.setItem("medasp-grifos",JSON.stringify(gfLer().filter(g=>g.id!==id)))}catch(x){}}route();return}
  const cp=e.target.closest("[data-dst-cp]");
  if(cp){const cid=cidDe(location.hash.slice(1));let t="",ti=null;gfDaMateria(cid).sort((a,b)=>{const x=gfPos(a),y=gfPos(b);return (x[0]-y[0])||(x[1]-y[1])||((a.bi||0)-(b.bi||0))}).forEach(g=>{if(g.ti!==ti){ti=g.ti;t+="\n"+ti+"\n"}t+="• "+String(g.t).trim()+(g.n?"\n   Nota: "+g.n:"")+"\n"});
    (navigator.clipboard?navigator.clipboard.writeText(t.trim()):Promise.reject()).then(()=>{cp.textContent="Copiado"},()=>{cp.textContent="Não deu para copiar"});return}
  const a=e.target.closest(".dst [data-gf-ir]");if(a){try{sessionStorage.setItem("gf-go",a.dataset.gfIr);sessionStorage.setItem("gf-fl",a.dataset.gfIr)}catch(x){}}});
/*/dest:js*/
"""

HOME_ITEM = r"""    {const n=gfDaMateria(c.id).length;h+=`<a class="item item-dst" href="#${c.id}/destaques"><span class="n">★</span><b>Destaques</b><span>${n?`${n} ${n===1?"trecho grifado":"trechos grifados"} · toque para rever e voltar ao texto`:"Tudo o que você grifar nesta matéria aparece aqui"}</span></a>`}
"""

# ---------------------------------------------------------------- módulo de grifo (gf)
GRIFA = r"""/*dest:gf*/
const emDest=()=>/\/destaques\/?$/.test(decodeURIComponent(location.hash));
function grifa(b,r,c){const id=Date.now().toString(36)+Math.random().toString(36).slice(2,5),an=anc(b),bs=[...((an&&document.getElementById(an))||root()).querySelectorAll(BLK)];
  const pre=document.createRange();pre.setStart(b,0);pre.setEnd(r.startContainer,r.startOffset);const t=r.toString();
  let k=0,p=pre.toString(),q=p.indexOf(t);while(q>=0){k++;q=p.indexOf(t,q+1)}
  const m=document.createElement("mark");m.className="gf";m.dataset.gf=id;
  try{m.appendChild(r.extractContents());r.insertNode(m)}catch(e){return null}
  G.push({id,pd:P.id,pg:pagina(),url:location.pathname.split("/").pop()+location.hash,an,bi:bs.indexOf(b),k,t:m.textContent,ti:titulo(b),se:secao(b),d:Date.now(),c:c||"y"});save();pinta(m);return id}
function tira(id){const m=document.querySelector(`mark.gf[data-gf="${id}"]`);if(m)m.replaceWith(...m.childNodes);G=G.filter(g=>g.id!==id);save()}
window.__gf={grifa,del:tira,lista:()=>G,BLK,aplicar};
/*/dest:gf*/
"""

CSS_JS = r"""<!--dest--><style data-dest>
.item-dst{border-color:color-mix(in srgb,#FFBE0B 45%,#323745)}
.item-dst .n{color:#FFBE0B}
.dst .gf-it a{font-family:inherit}
.dst .gf-ap{margin-top:22px}
::highlight(gf-pen){background:rgba(255,196,40,.38)}
@keyframes gf-flash{0%,60%{box-shadow:0 0 0 6px rgba(255,196,40,.55)}100%{box-shadow:0 0 0 0 rgba(255,196,40,0)}}
mark.gf.gf-ir{animation:gf-flash 1.8s ease-out 1}
html.gf-pen-on #app article,html.gf-pen-on #app .cols,html.gf-pen-on #app .book{touch-action:none}
html.gf-pen-on body{-webkit-touch-callout:none}
.gf-toast{white-space:nowrap;position:fixed;left:50%;bottom:calc(76px + env(safe-area-inset-bottom));transform:translateX(-50%);z-index:10001;display:flex;gap:12px;align-items:center;background:#070707;color:#E6E6EA;border:1px solid #323745;border-radius:999px;padding:8px 8px 8px 16px;font:600 14px Lato,system-ui,sans-serif;box-shadow:0 8px 24px rgba(0,0,0,.6)}
.gf-toast button{background:#FFBE0B;color:#1A1408;border:0;border-radius:999px;padding:8px 14px;font:700 13px Lato,system-ui,sans-serif;cursor:pointer;min-height:36px}
html[data-tema=claro] .gf-toast{background:#fff;color:#1A1408;border-color:#d9d2c3}
.gf-penbt{display:none}
html[data-caneta] .gf-penbt{display:inline-flex}
@media print{
 .item-dst,.gf-toast,.gf-penbt{display:none!important}
 body:not(.bookmode) #app>article.dst:not(.pa){display:block!important}
 html #app .dst .gf-it a{color:#000!important;border-left:2px solid #777!important;background:none!important;box-shadow:none!important;text-decoration:none!important}
 html #app .dst .gf-it button,html #app .dst .ap-gf,html #app .dst [data-dst-cp]{display:none!important}
 html #app .dst .gf-ap,html #app .dst .gf-sec,html #app .dst small{color:#000!important}
}
</style><script data-dest>(function(){
var R=document.documentElement,LS="xm-caneta-grifa";
function on(){try{return localStorage.getItem(LS)!=="0"}catch(e){return true}}
var BLK="p,li,td,th,h2,h3,h4,blockquote,dd,dt,figcaption";
var EXC="nav,header,button,a,input,textarea,select,.gf-pan,.gf-bar,.gf-fab,.gf-toast,.opts,.opt,.rv,.reveal,.tw,.ap-ctl,.pages,.pager,.endbar,.modo,.xm-cont,.toc,summary,.mcq,.qf,figure,.sl,.strip,.dst";
function emDest(){return /\/destaques\/?$/.test(decodeURIComponent(location.hash))}
function app(){return document.getElementById("app")}
function alvoOk(el){var a=app();return !!(el&&el.closest&&a&&a.contains(el)&&!el.closest(EXC)&&el.closest(BLK))}
function caret(x,y){var r=null;try{if(document.caretRangeFromPoint)r=document.caretRangeFromPoint(x,y);else if(document.caretPositionFromPoint){var p=document.caretPositionFromPoint(x,y);if(p){r=document.createRange();r.setStart(p.offsetNode,p.offset);r.collapse(true)}}}catch(e){}return r}
var d=null,penT=0,hv=0;
window.__penDown=false;
function marca(){R.classList.add("gf-pen-hover")}
function pen(e){return e.pointerType==="pen"}
function ordena(a,b){var r=document.createRange();if(a.compareBoundaryPoints(Range.START_TO_START,b)<=0){r.setStart(a.startContainer,a.startOffset);r.setEnd(b.startContainer,b.startOffset)}else{r.setStart(b.startContainer,b.startOffset);r.setEnd(a.startContainer,a.startOffset)}return r}
function pre(r){try{if(window.CSS&&CSS.highlights&&window.Highlight){if(r)CSS.highlights.set("gf-pen",new Highlight(r));else CSS.highlights.delete("gf-pen")}}catch(e){}}
function fim(){d=null;pre(null);R.classList.remove("gf-pen-on");setTimeout(function(){window.__penDown=false},120)}
document.addEventListener("pointerover",function(e){if(pen(e)){R.classList.add("gf-pen-hover");clearTimeout(hv);hv=setTimeout(function(){R.classList.remove("gf-pen-hover")},900)}},true);
document.addEventListener("pointerdown",function(e){
  if(!pen(e)||e.button>0&&e.button!==-1)return;if(e.buttons&32)return; /* borracha da caneta: não grifa */
  window.__penDown=true;penT=Date.now();
  if(!on()||emDest()||!window.__gf||!alvoOk(e.target)){return}
  var r=caret(e.clientX,e.clientY);if(!r)return;
  d={x:e.clientX,y:e.clientY,r:r,mv:false,id:e.pointerId};R.classList.add("gf-pen-on")},true);
document.addEventListener("touchstart",function(e){if(d&&window.__penDown&&Date.now()-penT<400&&e.cancelable)e.preventDefault()},{capture:true,passive:false});
document.addEventListener("touchmove",function(e){if(d&&e.cancelable)e.preventDefault()},{capture:true,passive:false});
document.addEventListener("pointermove",function(e){if(!pen(e))return;if(!d){return}
  if(e.pointerId!==d.id)return;var dx=e.clientX-d.x,dy=e.clientY-d.y;if(!d.mv&&dx*dx+dy*dy<64)return;d.mv=true;
  var r=caret(e.clientX,e.clientY);if(!r)return;d.f=r;pre(ordena(d.r,r))},true);
function trechos(r){var out=[],raiz=r.commonAncestorContainer;if(raiz.nodeType===3)raiz=raiz.parentNode;
  var w=document.createTreeWalker(raiz,NodeFilter.SHOW_TEXT,null),at=null;
  while(w.nextNode()){var n=w.currentNode;if(!r.intersectsNode(n))continue;var el=n.parentElement;if(!el)continue;
    if(el.closest("mark.gf")){at=null;continue}var b=el.closest(BLK);if(!b||b.closest(EXC)||!app().contains(b)){at=null;continue}
    var s=n===r.startContainer?r.startOffset:0,f=n===r.endContainer?r.endOffset:n.nodeValue.length;if(f<=s)continue;
    if(!at||at.b!==b){at={b:b,sn:n,so:s,en:n,eo:f,t:""};out.push(at)}at.en=n;at.eo=f;at.t+=n.nodeValue.slice(s,f)}
  return out.filter(function(x){return x.t.replace(/\s+/g,"").length>=2})}
function toast(ids){var o=document.querySelector(".gf-toast");if(o)o.remove();var t=document.createElement("div");t.className="gf-toast";t.setAttribute("role","status");
  t.innerHTML='<span>Destacado ✓</span><button type="button">Desfazer</button>';document.body.appendChild(t);
  var k=setTimeout(function(){t.remove()},4500);t.querySelector("button").onclick=function(){clearTimeout(k);ids.forEach(function(i){window.__gf.del(i)});t.remove()}}
function termina(e){if(!d||!pen(e)||e.pointerId!==d.id)return;var x=d;
  if(x.mv&&x.f&&e.type==="pointerup"){var r=ordena(x.r,x.f);if(!r.collapsed){var T=trechos(r),rs=T.map(function(t){var q=document.createRange();q.setStart(t.sn,t.so);q.setEnd(t.en,t.eo);return {q:q,b:t.b}}),ids=[];
      rs.forEach(function(z){var id=window.__gf.grifa(z.b,z.q,"y");if(id)ids.push(id)});
      if(ids.length){var s=getSelection();if(s)s.removeAllRanges();toast(ids)}}}
  fim()}
document.addEventListener("pointerup",termina,true);
document.addEventListener("selectstart",function(e){if(d)e.preventDefault()},true);
document.addEventListener("contextmenu",function(e){if(d||(window.__penDown&&Date.now()-penT<1500))e.preventDefault()},true);
document.addEventListener("pointercancel",function(e){if(d&&pen(e))fim()},true);
/* a impressão das apostilas (v145) cola a última aula lida depois da página; em Destaques só o próprio texto sai */
addEventListener("beforeprint",function(){if(emDest())document.querySelectorAll("#app>article.pa").forEach(function(a){a.remove()})});
/* botão para ligar/desligar (só aparece quando uma caneta já foi vista) */
function poe(){document.querySelectorAll("[data-ap-ctl],.ap-ctl").forEach(function(c){var b=c.querySelector(".gf-penbt");
  if(!b){b=document.createElement("button");b.type="button";b.className="gf-penbt";b.setAttribute("role","switch");b.title="Com a caneta ligada, passar a caneta sobre o texto grifa sozinho. Desligada, a caneta só rola e toca.";
    b.onclick=function(){try{localStorage.setItem(LS,on()?"0":"1")}catch(e){}poe()};c.appendChild(b)}
  b.setAttribute("aria-pressed",on());b.textContent="Caneta grifa: "+(on()?"ligada":"desligada")})}
poe();setInterval(poe,800);
/* ao voltar para o trecho vindo de Destaques, pisca o grifo */
setInterval(function(){document.querySelectorAll("mark.gf").forEach(function(m){if(m.dataset.fl)return;m.dataset.fl="1";try{if(sessionStorage.getItem("gf-fl")===m.dataset.gf){sessionStorage.removeItem("gf-fl");m.classList.add("gf-ir")}}catch(e){}})},400);
})();</script><!--/dest-->
"""

def patch(f):
    t = f.read_text(encoding="utf-8")
    # 1. página Destaques + rota + item na home (script principal)
    t = re.sub(r"/\*dest:js\*/.*?/\*/dest:js\*/\n", "", t, flags=re.S)
    t = re.sub(r"/\*dest:gf\*/.*?/\*/dest:gf\*/\n", "", t, flags=re.S)
    t = sub1(t, "/*/q:js*/\n", "/*/q:js*/\n" + MAIN_JS, "fim do bloco q:js")
    t = sub1(t, "function route(){const h=decodeURIComponent(location.hash.slice(1));CUR={deck:null,tot:0};document.body.classList.remove(\"ld-on\");\n",
             "function route(){const h=decodeURIComponent(location.hash.slice(1));CUR={deck:null,tot:0};document.body.classList.remove(\"ld-on\");\n  {const d=/^([\\w-]+)\\/destaques\\/?$/.exec(h);if(d&&CAT(d[1]))return destaques(d[1])}   /*dest:rota*/\n", "início da route")
    t = sub1(t, "    h+=`</div></div>`}\n  app.innerHTML=h+`</section>`;window.scrollTo(0,0)}",
             HOME_ITEM + "    h+=`</div></div>`}\n  app.innerHTML=h+`</section>`;window.scrollTo(0,0)}", "fim da home")
    # 2. módulo de grifo
    t = sub1(t, 'const CORES=[["y","Importante"],["r","Cai na prova"],["b","Não entendi"]],CN={y:"Importante",r:"Cai na prova",b:"Não entendi"};',
             'const CORES=[["y","Destacar"]],CN={y:"Destaque"};', "CORES")
    mig = ('let G=[];try{G=JSON.parse(localStorage.getItem(KEY)||"[]")}catch(e){}\n'
           '/*dest:mig*/{let mg=0;G.forEach(g=>{if(g.c&&g.c!=="y"){g.o=g.c;g.c="y";mg=1}if(!g.pd){const k=cidDe(g.url);if(k&&P.cat.some(c=>c.id===k)){g.pd=P.id;mg=1}}});if(mg){try{localStorage.setItem(KEY,JSON.stringify(G))}catch(e){}}}\n'
           'const GP=()=>G.filter(g=>!g.pd||g.pd===P.id);')
    t = sub1(t, 'let G=[];try{G=JSON.parse(localStorage.getItem(KEY)||"[]")}catch(e){}', mig, "G inicial")
    t = sub1(t, 'function fab(){fb.textContent="Destaques · "+G.length', 'function fab(){fb.textContent="Destaques · "+GP().length', "fab")
    t = sub1(t, "const por={};G.filter(", "const por={};GP().filter(", "por")
    t = sub1(t, '[["","Todos"]].concat(CORES).map(', '[].map(', "filtros")
    t = sub1(t, "if(!G.length)h+=", "if(!GP().length)h+=", "vazio")
    t = sub1(t, 'G.filter(g=>!F||(g.c||"y")===F).forEach(g=>{if(g.ti', 'GP().filter(g=>!F||(g.c||"y")===F).forEach(g=>{if(g.ti', "copiar")
    t = sub1(t, "G.filter(g=>g.pg===pg&&", "G.filter(g=>(!g.pd||g.pd===P.id)&&g.pg===pg&&", "aplicar")
    t = sub1(t, 'if(!b||b!==e||b.closest("nav,header,button,.gf-pan,.gf-bar")', 'if(!b||b!==e||emDest()||b.closest("nav,header,button,.gf-pan,.gf-bar")', "seleção")
    t = sub1(t, "G.push({id,pg:pagina(),", "G.push({id,pd:P.id,pg:pagina(),", "push")
    A = 'document.addEventListener("click",ev=>{const x=ev.target.closest("[data-gf-a]");'
    assert t.count(A) == 1
    t = t.replace(A, GRIFA + A, 1)
    t = sub1(t, "fb.onclick=painel;",
             'fb.onclick=()=>{const k=cidDe(location.hash);if(k&&CAT(k))location.hash=k+"/destaques";else painel()};', "fab clique")
    t = sub1(t, "new MutationObserver(()=>{clearTimeout(aplicar._t);aplicar._t=setTimeout(aplicar,120)}).observe(root(),{childList:true,subtree:true});",
             "/*dest:obs*/new MutationObserver(()=>{if(aplicar._t)return;aplicar._t=setTimeout(()=>{aplicar._t=0;aplicar()},150)}).observe(document.getElementById(\"app\")||root(),{childList:true,subtree:true});", "observer")
    # 3. Revisar cartão volta ao trecho certo
    t = sub1(t, 'h:location.hash,pg:g.pg||"",b:-1',
             'h:(g.url&&g.url.indexOf("#")>=0?g.url.slice(g.url.indexOf("#")):location.hash),pg:g.pg||"",b:-1', "revisar")
    # 4. rejeição de palma não pode barrar a própria caneta (touch da caneta em Safari/Android)
    t = sub1(t, "function palma(e){if(!R.dataset.caneta)return;",
             'function palma(e){if(!R.dataset.caneta)return;if(window.__penDown)return;var ct=e.changedTouches&&e.changedTouches[0];if(ct&&ct.touchType==="stylus")return;', "palma")
    # 5. bloco de css + js da caneta
    t = re.sub(r"<!--dest-->.*?<!--/dest-->\s*", "", t, flags=re.S)
    assert "</body>" in t
    t = t.replace("</body>", CSS_JS + "</body>", 1)
    f.write_text(t, encoding="utf-8")

for a in ["primeiro", "sexto", "oitavo"]:
    patch(RAIZ / "periodos" / a / "index.html")
    print(a, "ok")
