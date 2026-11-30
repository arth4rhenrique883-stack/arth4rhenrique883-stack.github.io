#!/usr/bin/env python3
"""ckp · provas antigas aprimoradas + cliques animados (30/11/2026). Idempotente.

Uso:  python3 ferramentas/provas-animacoes-ckp.py [raiz do repositório Pages]
Rode DEPOIS de design-ckp.py (e de qualquer outro script que regenere o bloco <!--ckp-->) e ANTES de offline.py.
Faz, em todo arquivo de periodos/ que tem o bloco <!--ckp-->:
  1. ajusta a aba "Questões para treinar" (p1..p8.html): origem "já caiu"/treino, situação (novas, erradas,
     acertadas), quantidade, desempenho por prova, pular, feedback ao responder, refazer só as erradas, atalhos;
  2. grava o bloco <!--ckp3-->…<!--/ckp3--> antes de </body>: CSS e JS da página "Questões" das apostilas
     (numeração, marcação acertei/errei, filtro de estado, grupos recolhíveis, progresso) e dos cliques animados.
O mesmo ajuste do item 1 também é aplicado em ferramentas/design-ckp.py, para que uma nova geração não o desfaça.
"""
import re, sys, pathlib

RAIZ = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
P = RAIZ / "periodos"

# ---------- 1. ajustes na aba "Questões para treinar" (texto do JS dentro do bloco ckp) ----------
SUBS = [
    ('F={g:"",d:"",t:""},S=null;', 'F={g:"",d:"",t:"",s:"",n:"10"},S=null,ER=[];'),
    ('function pool(){return (ITENS||[]).filter(function(i){return (!F.g||i.g===F.g)&&(!F.d||i.d===F.d)&&(!F.t||(F.t==="p"?i.k==="p":i.k==="q"))})}',
     'function pool(){return (ITENS||[]).filter(function(i){var h=H[i.id];return (!F.g||i.g===F.g)&&(!F.d||i.d===F.d)&&(!F.t||(F.t==="p"?i.ja:!i.ja))&&(!F.s||(F.s==="n"?!h:F.s==="e"?(h&&!h[0]):(h&&h[0])))})}\n'
     'function porProva(){var m={};ITENS.forEach(function(i){if(!i.ja)return;var k=i.g||"Geral",o=m[k]||(m[k]={t:0,v:0,a:0}),h=H[i.id];o.t++;if(h){o.v++;if(h[0])o.a++}});var ks=Object.keys(m).sort();if(!ks.length)return "";'
     'return \'<div class="tr-pp"><span>Já caiu em prova · seu desempenho</span>\'+ks.map(function(k){var o=m[k];return \'<div class="tr-pr"><b>\'+k+\'</b><div class="tr-bar2"><i class="v" style="width:\'+(o.v*100/o.t)+\'%"></i><i class="a" style="width:\'+(o.a*100/o.t)+\'%"></i></div><em>\'+o.a+" certas de "+o.v+" treinadas · "+o.t+" no total</em></div>"}).join("")+"</div>"}'),
    ('np=ITENS.filter(function(i){return i.k==="p"}).length;', 'np=ITENS.filter(function(i){return i.k==="p"}).length,nj=ITENS.filter(function(i){return i.ja}).length;'),
    (' h+=\'<div class="tr-fil">\';', ' h+=porProva();h+=\'<div class="tr-fil">\';'),
    (' if(np)h+=chips("Tipo","t",[["p","Casos de prova"],["q","Perguntas"]]);',
     ' if(nj)h+=chips("Origem","t",[["p","Já caiu em prova ("+nj+")"],["q","Treino ("+(r.tot-nj)+")"]]);\n'
     ' h+=chips("Situação","s",[["n","Ainda não treinadas"],["e","Para rever (erradas)"],["a","Acertadas"]]);\n'
     ' h+=\'<div class="tr-row"><span>Quantidade</span>\'+[["10","10"],["20","20"],["999","Todas"]].map(function(x){return \'<button type="button" class="tr-chip" data-f="n" data-v="\'+x[0]+\'" aria-pressed="\'+(F.n===x[0]?"true":"false")+\'">\'+x[1]+"</button>"}).join("")+"</div>";'),
    ("'>Treinar '+Math.min(10,pl.length)+' questões</button>'", "'>Treinar '+Math.min(+F.n||10,pl.length)+' questões</button>'"),
    ("' no filtro atual · '+np+' casos de prova antiga e '+(r.tot-np)+' perguntas neste período</p>'", "' no filtro atual · '+nj+' já caíram em prova e '+(r.tot-nj)+' são treino neste período</p>'"),
    ("return pl.slice(0,10).map(function(x){return x.i})}", "return pl.slice(0,+F.n||10).map(function(x){return x.i})}"),
    ("""'<span class="tr-tag">já caiu</span>'""", """'<span class="tr-tag">já caiu</span>'+(it.src?'<span class="tr-src">'+esc(strip(it.src))+'</span>':'')"""),
    ("""h+='<button type="button" class="tr-show" data-show>Mostrar resposta</button>""",
     """h+='<div class="tr-acts"><button type="button" class="tr-show" data-show>Mostrar resposta</button><button type="button" class="tr-pula" data-pula>Pular</button></div>"""),
    ("var h='<div class=\"tr-card tr-res\">", "ER=er;var h='<div class=\"tr-card tr-res\">"),
    ('<div class="tr-btns"><button type="button" class="tr-go" data-go>Treinar de novo</button>',
     '<div class="tr-btns">\'+(er.length?\'<button type="button" class="tr-go" data-redo>Refazer só as erradas (\'+er.length+\')</button>\':\'\')+\'<button type="button" class="tr-go" data-go>Treinar de novo</button>'),
    (' if(t.closest("[data-go]")){',
     ' if(t.closest("[data-redo]")){if(!ER.length)return;S={l:ER.slice(),n:0,r:{}};pergunta();return}\n'
     ' if(t.closest("[data-pula]")&&S){S.l.push(S.l.splice(S.n,1)[0]);pergunta();return}\n'
     ' if(t.closest("[data-go]")){'),
    ('var b=t.closest("[data-show]");b.hidden=true;', 'var b=t.closest("[data-show]");b.parentNode.hidden=true;'),
    (' var r=t.closest("[data-r]");if(r&&S){var it=S.l[S.n],ok=r.dataset.r==="1";S.r[it.id]=ok;H[it.id]=[ok?1:0,Date.now()];grava();S.n++;if(S.n>=S.l.length)fim();else pergunta()}});',
     ' var r=t.closest("[data-r]");if(r&&S&&!S.w){var SS=S,it=S.l[S.n],ok=r.dataset.r==="1";S.w=1;SS.r[it.id]=ok;H[it.id]=[ok?1:0,Date.now()];grava();\n'
     '  r.classList.add("sel");var cd=V.querySelector(".tr-card");if(cd){cd.classList.add(ok?"fb-ok":"fb-no");cd.insertAdjacentHTML("beforeend",\'<p class="tr-fbm \'+(ok?"ok":"no")+\'">\'+(ok?"Acerto anotado. Esta volta só depois das outras.":"Anotada para rever: volta primeiro nas próximas rodadas.")+"</p>")}\n'
     '  setTimeout(function(){if(S!==SS)return;S.w=0;S.n++;if(S.n>=S.l.length)fim();else pergunta()},matchMedia("(prefers-reduced-motion:reduce)").matches?0:650)}});\n'
     'addEventListener("keydown",function(e){if(location.hash!=="#treinar"||!S||S.w||e.ctrlKey||e.metaKey||e.altKey||/INPUT|TEXTAREA|SELECT/.test((e.target||{}).tagName||""))return;\n'
     ' var k=e.key.toLowerCase(),s=V.querySelector("[data-show]"),rt=V.querySelector(".tr-rate"),vis=rt&&!rt.hidden;\n'
     ' if(k==="m"&&s&&!s.parentNode.hidden)s.click();else if(vis&&(k==="a"||k==="1"))rt.querySelector(".ok").click();else if(vis&&(k==="e"||k==="2"))rt.querySelector(".no").click();else if(k==="p"&&!vis){var pb=V.querySelector("[data-pula]");pb&&pb.click()}});'),
]
# a única troca acima que não pode falhar em silêncio é conferida em aplica_treino()


def aplica_treino(t, nome):
    if "[data-pula]" in t:
        return t  # já aplicado
    if 'F={g:"",d:"",t:""},S=null;' not in t:
        return t  # arquivo sem a aba de questões (leitores)
    for a, b in SUBS:
        if a not in t:
            raise SystemExit(f"{nome}: trecho não encontrado -> {a[:70]}")
        t = t.replace(a, b, 1)
    return t


# ---------- 2. bloco ckp3 ----------
CSS = r"""
/* ckp3 · cliques animados: só escala/opacidade curtas, nada se perde se o aparelho pedir menos movimento */
@media (prefers-reduced-motion:no-preference){
:is(.ck-card,.item,.card,.mat,.bitem,.ap-card,.stat,.grade,.btn2,.opt,.tr-chip,.tr-go,.tr-show,.tr-pula,.tr-rate button,.qf button,.ck-rate button,.ck-qbar button,nav.pers a,.tr-sair,.ck-ct,.ck-volta){transition:scale .16s cubic-bezier(.2,.7,.2,1),border-color .2s,background-color .2s,color .2s,box-shadow .25s,transform .2s}
:is(.ck-card,.item,.card,.mat,.bitem,.ap-card,.stat,.grade,.btn2,.opt,.tr-chip,.tr-go,.tr-show,.tr-pula,.tr-rate button,.qf button,.ck-rate button,.ck-qbar button,nav.pers a,.tr-sair):active{scale:.972}
.ck-pop{animation:ck-pop .38s cubic-bezier(.2,.8,.3,1) both}
@keyframes ck-pop{0%{scale:.965}55%{scale:1.018}100%{scale:1}}
.mcq .opt.ok{animation:ck-acerto .45s cubic-bezier(.2,.8,.3,1) both}
.mcq .opt.no{animation:ck-erro .4s ease both}
@keyframes ck-acerto{0%{scale:.97}55%{scale:1.02}100%{scale:1}}
@keyframes ck-erro{0%,100%{translate:0}20%{translate:-4px}45%{translate:4px}70%{translate:-2px}}
.out.a:not([hidden]),.mcq .exp:not([hidden]),.tr-ans:not([hidden]),.tr-rate:not([hidden]),.ck-rate:not([hidden]){animation:ck-abre .32s cubic-bezier(.2,.7,.2,1) both}
@keyframes ck-abre{from{opacity:0;translate:0 -6px}to{opacity:1;translate:0}}
.tr-card.fb-ok{animation:ck-fbok .6s ease both}.tr-card.fb-no{animation:ck-fbno .6s ease both}
@keyframes ck-fbok{0%{box-shadow:0 0 0 0 rgba(60,196,142,.5)}100%{box-shadow:0 0 0 14px rgba(60,196,142,0)}}
@keyframes ck-fbno{0%{box-shadow:0 0 0 0 rgba(194,65,74,.5)}100%{box-shadow:0 0 0 14px rgba(194,65,74,0)}}
.tr-rate button.sel{animation:ck-pop .38s cubic-bezier(.2,.8,.3,1) both}
.ck-qit-in{animation:ck-abre .3s ease both}
}
@media (prefers-reduced-motion:reduce){.ck-pop{animation:none}}
/* ckp3 · treinar: origem, situação, desempenho por prova, pular, feedback */
.tr-src{padding:3px 0;color:var(--muted);letter-spacing:.04em;text-transform:none;font-weight:600;font-size:11.5px}
.tr-pp{display:flex;flex-direction:column;gap:7px;padding:12px;border:1px solid #1d2326;border-radius:12px;background:#0a0c0d}
.tr-pp>span{font:700 10.5px/1 Lato,system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#FFBE0B}
.tr-pr{display:grid;grid-template-columns:34px 1fr;gap:2px 10px;align-items:center}
.tr-pr b{font:900 13px Lato,system-ui,sans-serif;color:#f1f1f1}
.tr-pr em{grid-column:2;font:400 11.5px/1.3 Lato,system-ui,sans-serif;font-style:normal;color:var(--muted)}
.tr-bar2{position:relative;height:6px;border-radius:6px;background:#161b1d;overflow:hidden}
.tr-bar2 i{position:absolute;left:0;top:0;bottom:0;border-radius:6px;transition:width .5s cubic-bezier(.2,.7,.2,1)}
.tr-bar2 .v{background:rgba(79,150,234,.55)}.tr-bar2 .a{background:var(--ck-verde)}
.tr-acts{display:grid;grid-template-columns:1fr auto;gap:10px}.tr-acts[hidden]{display:none!important}
.tr-pula{min-height:46px;padding:0 16px;border-radius:12px;border:1px solid #232a2d;background:transparent;color:var(--muted);font:700 12px Lato,system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;cursor:pointer}
.tr-pula:hover{color:var(--fg);border-color:#3a464b}
.tr-card.fb-ok{border-color:var(--ck-verde)}.tr-card.fb-no{border-color:#c2414a}
.tr-rate button.sel{background:rgba(255,255,255,.07);color:#fff}
.tr-fbm{margin:0;font:600 12.5px/1.5 Lato,system-ui,sans-serif;text-align:center}.tr-fbm.ok{color:var(--ck-verde)}.tr-fbm.no{color:#e0646d}
/* ckp3 · página Questões das apostilas */
.ck-qbar{display:flex;flex-direction:column;gap:10px;margin:14px 0 6px;padding:12px;border:1px solid var(--line,#1d2326);border-radius:12px}
.ck-qbar .ck-res{margin:0;font:500 13px/1.5 var(--head,Lato,system-ui,sans-serif);color:var(--muted)}
.ck-qbar .ck-res b{color:var(--fg)}
.ck-qprog{height:5px;border-radius:5px;background:var(--line,#161b1d);overflow:hidden;display:flex}
.ck-qprog i{display:block;height:100%;transition:width .4s cubic-bezier(.2,.7,.2,1)}
.ck-qprog .a{background:var(--ck-verde,#3CC48E)}.ck-qprog .e{background:#c2414a}
.ck-qbar .ck-row{display:flex;flex-wrap:wrap;gap:6px}
.ck-qbar button{font:600 12.5px/1 var(--head,Lato,system-ui,sans-serif);color:var(--muted);background:transparent;border:1px solid var(--line,#232a2d);border-radius:999px;padding:9px 13px;min-height:38px;cursor:pointer}
.ck-qbar button[aria-pressed=true]{color:var(--fg);border-color:var(--ck-azul,#4F96EA)}
.ck-qbar button span{font:500 11px var(--mono,monospace);margin-left:6px;opacity:.75}
.qit .ck-n{font:600 11px var(--mono,monospace);color:var(--muted);letter-spacing:.04em;margin-right:2px}
.qit .ck-st{font:700 11px var(--mono,monospace);margin-left:auto;padding:2px 8px;border-radius:999px;border:1px solid transparent}
.qit .ck-st.ok{color:var(--ck-verde,#3CC48E);border-color:currentColor}.qit .ck-st.no{color:#e0646d;border-color:currentColor}
.qmeta{align-items:center}
.ck-rate{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:8px}
.ck-rate[hidden]{display:none!important}
.ck-rate>span{font:500 12.5px var(--head,Lato,system-ui,sans-serif);color:var(--muted)}
.ck-rate button{min-height:40px;padding:0 16px;border-radius:10px;border:1px solid var(--line,#2a3338);background:transparent;color:var(--fg);font:700 13px var(--head,Lato,system-ui,sans-serif);cursor:pointer}
.ck-rate .ok:hover,.ck-rate .ok[aria-pressed=true]{border-color:var(--ck-verde,#3CC48E);background:rgba(60,196,142,.14)}
.ck-rate .no:hover,.ck-rate .no[aria-pressed=true]{border-color:#c2414a;background:rgba(194,65,74,.14)}
section.qg>h2.ck-gh{cursor:pointer;display:flex;align-items:center;gap:8px;-webkit-user-select:none;user-select:none}
section.qg>h2.ck-gh::before{content:"▾";font-size:.8em;color:var(--muted);transition:transform .2s}
section.qg.ck-col>h2.ck-gh::before{transform:rotate(-90deg)}
section.qg>h2.ck-gh .ck-gc{margin-left:auto;font:500 11px var(--mono,monospace);color:var(--muted)}
section.qg>h2.ck-gh:focus-visible{outline:2px solid var(--ck-azul,#4F96EA);outline-offset:3px}
.qg.ck-col>.qit{display:none}
"""

JS = r"""
(function(){
/* cliques animados: ao soltar, a caixa dá um pequeno "pop" (escala), sem mexer em layout */
var SEL=".ck-card,.item,.card,.mat,.bitem,.ap-card,.grade,.btn2,.opt,.tr-chip,.tr-go,.tr-show,.tr-pula,.tr-rate button,.qf button,.ck-rate button,.ck-qbar button,nav.pers a,.tr-sair";
if(!matchMedia("(prefers-reduced-motion:reduce)").matches){
 document.addEventListener("click",function(e){var t=e.target.closest&&e.target.closest(SEL);if(!t||t.disabled)return;
  t.classList.remove("ck-pop");void t.offsetWidth;t.classList.add("ck-pop");
  t.addEventListener("animationend",function f(ev){if(ev.animationName!=="ck-pop")return;t.classList.remove("ck-pop");t.removeEventListener("animationend",f)})},true)}
/* página Questões das apostilas */
var app=document.getElementById("app");if(!app)return;
var KEY="ckp-pv",M={};try{M=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){}
function grava(){try{localStorage.setItem(KEY,JSON.stringify(M))}catch(e){}}
function hs(s){var h=5381;s=String(s||"");for(var i=0;i<s.length;i++)h=((h<<5)+h+s.charCodeAt(i))|0;return (h>>>0).toString(36)}
function chave(q){var e=q.querySelector(".stem")||q.querySelector(".case>p")||q;return "q"+hs((q.querySelector(".kick")||{textContent:""}).textContent+"|"+e.textContent.slice(0,220))}
var ST=(function(){try{return sessionStorage.getItem("ck-st")||""}catch(e){return ""}})();
function itens(){return [].slice.call(app.querySelectorAll("article .qit"))}
function conta(){var its=itens(),n=its.length,a=0,e=0,pa=0;its.forEach(function(q){var m=M[q.dataset.ck];if(m){m[0]?a++:e++}if(q.querySelector(".qpa"))pa++});return {n:n,a:a,e:e,pa:pa}}
function pinta(){var c=conta(),bar=app.querySelector(".ck-qbar");if(!bar)return;
 var f=c.a+c.e;bar.querySelector(".ck-res").innerHTML="<b>"+f+" de "+c.n+"</b> marcadas"+(f?" · <b>"+Math.round(c.a*100/f)+"%</b> de acerto":"")+(c.pa?" · "+c.pa+" de provas antigas nesta lista":"");
 bar.querySelector(".ck-qprog .a").style.width=(c.n?c.a*100/c.n:0)+"%";bar.querySelector(".ck-qprog .e").style.width=(c.n?c.e*100/c.n:0)+"%";
 var cnt={"":c.n,n:c.n-f,e:c.e,a:c.a};bar.querySelectorAll("[data-ck-st]").forEach(function(b){b.setAttribute("aria-pressed",b.dataset.ckSt===ST);b.querySelector("span").textContent=cnt[b.dataset.ckSt]});
 itens().forEach(function(q){var m=M[q.dataset.ck],ok=ST===""||(ST==="n"&&!m)||(ST==="e"&&m&&!m[0])||(ST==="a"&&m&&m[0]);q.hidden=!ok;
  var s=q.querySelector(".ck-st");if(s){s.className="ck-st"+(m?(m[0]?" ok":" no"):"");s.textContent=m?(m[0]?"✓ acertei":"✗ rever"):""}});
 app.querySelectorAll("section.qg").forEach(function(g){var its=[].slice.call(g.querySelectorAll(".qit")),f2=its.filter(function(q){return M[q.dataset.ck]}).length,c2=g.querySelector(".ck-gc");if(c2)c2.textContent=f2+"/"+its.length;
  if(its.length&&its.every(function(q){return q.hidden})){g.dataset.ckH="1";g.hidden=true}else if(g.dataset.ckH){delete g.dataset.ckH;g.hidden=false}})}
function marca(q,ok){M[q.dataset.ck]=[ok?1:0,Date.now()];grava();
 q.querySelectorAll(".ck-rate button").forEach(function(b){b.setAttribute("aria-pressed",(b.dataset.v==="1")===ok)});pinta()}
function ratingBox(q,mostra){var r=q.querySelector(".ck-rate");if(r)return r;r=document.createElement("div");r.className="ck-rate";r.hidden=!mostra;
 r.innerHTML='<span>Você acertou?</span><button type="button" class="ok" data-v="1" aria-pressed="false">Acertei</button><button type="button" class="no" data-v="0" aria-pressed="false">Errei</button>';
 r.addEventListener("click",function(e){var b=e.target.closest("button[data-v]");if(b)marca(q,b.dataset.v==="1")});
 return r}
function liga(){
 var its=itens();if(!its.length||app.querySelector(".ck-qbar"))return;
 var qfs=app.querySelectorAll(".qf"),qf=qfs[qfs.length-1];if(!qf)return;
 its.forEach(function(q,i){q.dataset.ck=chave(q);q.classList.add("ck-qit-in");
  var meta=q.querySelector(".qmeta");if(meta){var n=document.createElement("span");n.className="ck-n";n.textContent="Q"+(i+1);meta.insertBefore(n,meta.firstChild);var s=document.createElement("span");s.className="ck-st";var a=meta.querySelector("a");a?meta.insertBefore(s,a):meta.appendChild(s)}
  var pv=q.querySelector(".pv"),mc=q.querySelector(".mcq");
  if(pv){var r=ratingBox(q,false),out=pv.querySelector(".out.a"),rv=pv.querySelector(".rv");
   if(out)out.after(r);else pv.appendChild(r);
   if(rv)rv.addEventListener("click",function(){setTimeout(function(){r.hidden=!(out&&!out.hidden)},0)})}
  if(mc){var r2=ratingBox(q,false);mc.after(r2);r2.hidden=true;r2.querySelector("span").textContent="Marcar este resultado?";
   mc.querySelectorAll(".opt").forEach(function(o){o.addEventListener("click",function(){if(mc.dataset.ckFeito)return;mc.dataset.ckFeito="1";
     setTimeout(function(){marca(q,+o.dataset.i===+mc.dataset.ok)},0)})})}
 });
 var bar=document.createElement("div");bar.className="ck-qbar";
 bar.innerHTML='<p class="ck-res"></p><div class="ck-qprog"><i class="a"></i><i class="e"></i></div><div class="ck-row" role="group" aria-label="Situação das questões"><button type="button" data-ck-st="" aria-pressed="true">Todas<span>0</span></button><button type="button" data-ck-st="n" aria-pressed="false">Não feitas<span>0</span></button><button type="button" data-ck-st="e" aria-pressed="false">Para rever<span>0</span></button><button type="button" data-ck-st="a" aria-pressed="false">Acertadas<span>0</span></button><button type="button" data-ck-col aria-pressed="false">Recolher grupos</button></div>';
 qf.after(bar);
 bar.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;
  if(b.hasAttribute("data-ck-col")){var gs=app.querySelectorAll("section.qg"),fecha=b.getAttribute("aria-pressed")!=="true";gs.forEach(function(g){g.classList.toggle("ck-col",fecha)});b.setAttribute("aria-pressed",fecha);b.textContent=fecha?"Abrir grupos":"Recolher grupos";return}
  if(b.hasAttribute("data-ck-st")){ST=b.dataset.ckSt;try{sessionStorage.setItem("ck-st",ST)}catch(x){}pinta()}});
 app.querySelectorAll("section.qg>h2").forEach(function(h){h.classList.add("ck-gh");h.tabIndex=0;h.setAttribute("role","button");h.insertAdjacentHTML("beforeend",'<span class="ck-gc"></span>');
  var tg=function(){var g=h.parentNode;g.classList.toggle("ck-col");h.setAttribute("aria-expanded",!g.classList.contains("ck-col"))};h.setAttribute("aria-expanded","true");
  h.addEventListener("click",tg);h.addEventListener("keydown",function(e){if(e.key==="Enter"||e.key===" "){e.preventDefault();tg()}})});
 pinta()}
var pend=0;new MutationObserver(function(){if(pend)return;pend=requestAnimationFrame(function(){pend=0;try{liga()}catch(e){}})}).observe(app,{childList:true,subtree:true});
try{liga()}catch(e){}
})();
"""

BLOCO = "<!--ckp3--><style data-ckp3>" + CSS + "</style><script data-ckp3>" + JS + "</script><!--/ckp3-->\n"


def patch(f):
    t = f.read_text(encoding="utf-8")
    o = t
    t = aplica_treino(t, f.name)
    t = re.sub(r"<!--ckp3-->.*?<!--/ckp3-->\s*", "", t, flags=re.S)
    assert "</body>" in t, f
    t = t.replace("</body>", BLOCO + "</body>", 1)
    if t != o:
        f.write_text(t, encoding="utf-8")
    return t != o


for f in sorted(P.rglob("*.html")):
    if "<!--/ckp-->" in f.read_text(encoding="utf-8"):
        print(("alterado " if patch(f) else "igual     ") + str(f.relative_to(P)))

# o mesmo texto do item 1 no gerador, para que uma nova geração mantenha o ajuste
g = RAIZ / "ferramentas" / "design-ckp.py"
if g.exists():
    s = g.read_text(encoding="utf-8")
    s2 = aplica_treino(s, g.name)
    if s2 != s:
        g.write_text(s2, encoding="utf-8")
        print("alterado ferramentas/design-ckp.py")
