#!/usr/bin/env python3
"""ckp · animação de abertura (28/11/2026). Idempotente; rodar depois de design-ckp.py e antes de offline.py.

Uso:  python3 ferramentas/splash-ckp.py            (a partir da raiz do repositório Pages)
Injeta, logo depois de <body>, em periodos/index.html e p1..p8.html, o bloco <!--ck-splash-->…<!--/ck-splash-->:
  CSS + SVG + 6 linhas de JS. Só aparece na abertura a frio (sessionStorage), some sozinha por CSS
  (não depende de JS nem do carregamento), toque pula, prefers-reduced-motion = versão estática breve.
O bloco fica dentro das páginas, então já vai no precache offline (sw.js). Não mexe em sw.js.
"""
import re, sys, pathlib
P = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve() / "periodos"
ALVOS = ["index.html"] + [f"p{i}.html" for i in range(1, 9)]

TRACO = "M20 34H62L66 30H70L74 34H100L104 38L109 15L115 25L120 6L125 25L131 15L136 42L140 34H160L166 28H172L178 34H220"
BLOCO = r"""<!--ck-splash-->
<style>
#ck-splash{position:fixed;inset:0;z-index:2147483000;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:clamp(10px,3.2vh,22px);background:#000;color:#f3f3f3;font-family:Lato,system-ui,sans-serif;animation:cks-out .4s ease 1.9s forwards;-webkit-tap-highlight-color:transparent}
#ck-splash[hidden]{display:none}
#ck-splash .cks-mono{font:700 clamp(54px,17vw,92px)/1 Lato,system-ui,sans-serif;letter-spacing:.08em;margin-right:-.08em;text-shadow:0 0 28px rgba(255,190,11,.18)}
#ck-splash .cks-mono b{font-weight:700}
#ck-splash .cks-c{color:#3CC48E}#ck-splash .cks-k{color:#4F96EA}
#ck-splash svg{width:min(76vw,360px);height:auto;overflow:visible;display:block}
#ck-splash .cks-nome{font:300 clamp(15px,4.4vw,19px)/1 Lato,system-ui,sans-serif;letter-spacing:.3em;margin-right:-.3em;text-transform:uppercase;color:#d9d9d9}
#ck-splash .cks-nome b{font-weight:700;color:#FFBE0B}
#ck-splash .cks-lin{width:44px;height:2px;border-radius:2px;background:linear-gradient(90deg,#3CC48E,#FFBE0B,#4F96EA)}
#ck-splash .cks-base{opacity:.22}
#ck-splash .cks-tr{stroke-dasharray:100;stroke-dashoffset:0}
#ck-splash .cks-gl{opacity:.35}
#ck-splash .cks-rq{transform-box:fill-box;transform-origin:50% 55%}
#ck-splash .cks-anel{fill:none;stroke:#FFBE0B;stroke-width:1.4;opacity:0;transform-box:fill-box;transform-origin:center}
@media (prefers-reduced-motion:no-preference){
#ck-splash{animation:cks-out .45s cubic-bezier(.4,0,.2,1) 1.85s forwards}
#ck-splash .cks-mono{animation:cks-up .6s cubic-bezier(.2,.8,.2,1) .15s both}
#ck-splash .cks-tr{stroke-dashoffset:100;animation:cks-tr .95s cubic-bezier(.45,.05,.4,1) .3s forwards}
#ck-splash .cks-base{animation:cks-fade .5s ease .3s both}
#ck-splash .cks-gl{animation:cks-tr .95s cubic-bezier(.45,.05,.4,1) .3s forwards,cks-gl .95s ease .3s both}
#ck-splash .cks-b{opacity:0;animation:cks-b .5s ease .78s forwards,cks-beat .55s cubic-bezier(.3,.7,.3,1) .8s both}
#ck-splash .cks-anel{animation:cks-anel .9s cubic-bezier(.2,.7,.2,1) .8s both}
#ck-splash .cks-nome{animation:cks-up .6s cubic-bezier(.2,.8,.2,1) .95s both}
#ck-splash .cks-lin{animation:cks-lin .6s cubic-bezier(.2,.8,.2,1) 1.1s both}
}
@keyframes cks-out{to{opacity:0;visibility:hidden}}
@keyframes cks-up{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes cks-fade{from{opacity:0}}
@keyframes cks-tr{to{stroke-dashoffset:0}}
@keyframes cks-gl{0%{opacity:0}60%{opacity:.5}100%{opacity:.3}}
@keyframes cks-b{to{opacity:1}}
@keyframes cks-beat{0%{transform:scale(1)}35%{transform:scale(1.16)}100%{transform:scale(1)}}
@keyframes cks-anel{0%{opacity:.85;transform:scale(.4)}100%{opacity:0;transform:scale(5)}}
@keyframes cks-lin{from{opacity:0;transform:scaleX(0)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){#ck-splash{animation:cks-out .3s ease .9s forwards}#ck-splash .cks-anel{display:none}}
</style>
<div id="ck-splash" aria-hidden="true">
<div class="cks-mono"><b class="cks-c">C</b><b class="cks-k">K</b></div>
<svg viewBox="20 0 200 46"><defs><linearGradient id="cks-g" x1="20" y1="0" x2="220" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ff5d8f"/><stop offset=".5" stop-color="#3fd6e6"/><stop offset="1" stop-color="#a77bff"/></linearGradient></defs>
<g fill="none" stroke="url(#cks-g)" stroke-linejoin="round" stroke-linecap="round"><path class="cks-base" d="@@T@@" stroke-width="1.4"/><path class="cks-gl cks-tr" d="@@T@@" pathLength="100" stroke-width="5" style="filter:blur(3px)"/><path class="cks-tr" d="@@T@@" pathLength="100" stroke-width="2.2"/><g class="cks-b cks-rq" stroke-width="1.3"><circle cx="109" cy="12.4" r="2.3"/><circle cx="120" cy="3.4" r="2.3"/><circle cx="131" cy="12.4" r="2.3"/></g></g><circle class="cks-anel" cx="120" cy="20" r="14"/></svg>
<div class="cks-nome">Caro-Kann <b>Med</b></div><i class="cks-lin"></i>
</div>
<script>(function(){var s=document.getElementById("ck-splash");try{if(sessionStorage.getItem("ck-splash")){s.remove();return}sessionStorage.setItem("ck-splash","1")}catch(e){}
function f(){if(s.parentNode)s.remove()}s.addEventListener("click",f);s.addEventListener("animationend",function(e){if(e.animationName==="cks-out")f()});setTimeout(f,3200)})()</script>
<!--/ck-splash-->
"""
BLOCO = BLOCO.replace("@@T@@", TRACO)

for nome in ALVOS:
    f = P / nome
    h = f.read_text(encoding="utf-8")
    h = re.sub(r"<!--ck-splash-->.*?<!--/ck-splash-->\n?", "", h, flags=re.S)
    h, n = re.subn(r"(<body[^>]*>\n?)", lambda m: m.group(1) + BLOCO, h, count=1)
    assert n == 1, nome
    f.write_text(h, encoding="utf-8")
    print("ok", nome)
