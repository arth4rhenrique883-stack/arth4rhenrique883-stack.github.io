/* ckp · documento de impressão da apostila (28/11/2026). Usa CKL (impressao-limpa.js) e as funções do leitor
   (CAT, block, lance, strip, esc). Monta #ck-imp fora do #app: na impressão só ele aparece, então nada do leitor
   (painel "Slide ao lado", contadores, barras, efeitos de tela) entra no papel. */
(function(){
var ROT=/^#([\w-]+)\/resumos\/(\d+)/,FORA={slides:1,vera:1,escreva:1,naegele:1,img:1},MANTEM={t:1,deck:1,n:1,ok:1,tot:1};
var MB=(function(){var u=navigator.userAgent,m=/Chrome\/(\d+)/.exec(u);return !!(m&&+m[1]>=131&&!/CriOS|EdgiOS|FxiOS|OPiOS/.test(u))})();
function lb(o,k){if(typeof o==="string"){if((k==="v"&&/^\s*<svg/i.test(o)))return o;return CKL.texto(o)}
 if(Array.isArray(o))return o.map(function(x){return lb(x,k)});
 if(o&&typeof o==="object"){var r={};for(var kk in o){var v=o[kk];r[kk]=MANTEM[kk]||(kk==="src"&&typeof v==="string"&&!/\s/.test(v))?v:lb(v,kk)}return r}return o}
function bloco(b){if(FORA[b.t])return "";
 if(b.t==="box"&&/como (?:ler|usar|estudar)|legenda|antes de começar|sobre (?:esta|a) apostila/i.test(b.label||""))return "";
 if(b.t==="html")return "";
 var c=lb(b);
 if(b.t==="mcq")c.src=/slide|aula|elaborad|material|professor|prof\.|criad/i.test(b.src||"")||!b.src?"Questão":c.src;
 if((b.t==="prova")&&/slide/i.test(b.src||""))c.src=CKL.texto(b.src);
 try{return b.t==="lance"?lance(c):block(c)}catch(e){return ""}}
function arruma(R){
 R.querySelectorAll(".btn2,button.rv,.sl,.strip,.th,.zb,.calc,script,style:not(svg style)").forEach(function(e){e.remove()});
 R.querySelectorAll("figure").forEach(function(f){if(f.querySelector("img")&&!f.querySelector("svg"))f.remove()});
 R.querySelectorAll("img").forEach(function(e){e.remove()});
 R.querySelectorAll("[hidden]").forEach(function(e){e.removeAttribute("hidden")});
 R.querySelectorAll(".mcq").forEach(function(q){var ok=+q.getAttribute("data-ok");q.querySelectorAll("button.opt").forEach(function(b,i){var d=document.createElement("div");d.className="opt"+(i===ok?" ok-c":"");d.innerHTML=b.innerHTML;b.replaceWith(d)});
  var ex=q.querySelector(".exp");if(ex&&!ex.querySelector(".k")){var k=document.createElement("span");k.className="k";k.textContent="Comentário";ex.prepend(k)}
  var g=q.querySelector(".exp .k");if(g&&ok>=0)g.textContent="Gabarito: "+"ABCDEFGH"[ok]+" · Comentário"});
 R.querySelectorAll(".qi").forEach(function(q){var a=q.querySelector(".a");if(a)a.insertAdjacentHTML("afterbegin","<b class=\"rsp\">Resposta: </b>")});
 R.querySelectorAll(".lance .a").forEach(function(a){if(!a.querySelector(".rsp"))a.insertAdjacentHTML("afterbegin","<b class=\"rsp\">Resposta: </b>")});
 R.querySelectorAll(".case .out,.pv .out").forEach(function(a){a.insertAdjacentHTML("afterbegin","<span class=\"k\">Resposta comentada</span>")});
 R.querySelectorAll("a").forEach(function(a){a.removeAttribute("target")});
 /* rede de segurança: qualquer "slide" que sobrou some do texto */
 var w=document.createTreeWalker(R,NodeFilter.SHOW_TEXT),n,L=[];while(n=w.nextNode())L.push(n);
 L.forEach(function(t){var v=t.nodeValue,o=v;
  v=v.replace(/\s*\(\s*slides?\s+[\d\s,–-]+(?:e|a)?[\d\s]*\)/gi,"").replace(/\bslides?\s+\d+(?:\s*(?:,|e|a|–|-)\s*\d+)*/gi,"").replace(/\bslides?\b/g,"texto").replace(/\bSlides?\b/g,"Texto");
  if(v!==o)t.nodeValue=v});
 for(var i=0;i<3;i++)R.querySelectorAll("p,li,ul,ol,div:not(.opt):not(.opts),h2,h3,span.kick,b.t,figcaption").forEach(function(e){if(!e.querySelector("svg,table,img")&&!e.textContent.replace(/[\s·:,.;()]+/g,""))e.remove()});
 /* h2 sem conteúdo depois (seção inteira era de slides) sai também */
 R.querySelectorAll("h2").forEach(function(h){var x=h.nextElementSibling;if(!x||x.tagName==="H2")h.remove()});
 R.querySelectorAll(".box,.qz,.case,.mcq,.tw").forEach(function(b){if(b.textContent.length>700)b.classList.add("lg")});
}
var LOGO='<svg class="ci-logo" role="img" aria-label="CK Caro-Kann Med" viewBox="0 0 262 58"><g fill="none" stroke="#111" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"><path d="M44 15.5A20 20 0 1 0 44 44.5"/><path d="M60 10V50M84 10L61.5 30L84 50"/></g><g transform="translate(97 1) scale(1.15)" fill="none" stroke="#3a3a3a" stroke-linejoin="round" stroke-linecap="round"><path d="M0 34H22L26 30H30L34 34H50L54 38L59 15L65 25L70 6L75 25L81 15L86 42L90 34H106L112 28H118L124 34H140" stroke-width="4.2"/><g stroke-width="2.8" fill="#fff"><circle cx="59" cy="12.4" r="3.3"/><circle cx="70" cy="3.4" r="3.3"/><circle cx="81" cy="12.4" r="3.3"/></g></g></svg>';
function monta(){var m=ROT.exec(location.hash);if(!m||typeof CAT!=="function")return false;var c=CAT(m[1]);if(!c||!window.__DS||!window.__DS[c.id])return false;
 var s=window.__DS[c.id].sections[+m[2]];if(!s)return false;
 var R=document.getElementById("ck-imp");if(!R){R=document.createElement("div");R.id="ck-imp";R.setAttribute("lang","pt-BR");document.body.appendChild(R)}
 if(R.getAttribute("data-k")===location.hash&&R.firstChild){document.body.classList.add("ck-imp-on");return true}
 var kick=[c.nome,s.av||c.av].filter(Boolean).join(" · ");
 var h='<header class="ci-h">'+LOGO+'<p class="ci-k">'+esc(CKL.texto(kick))+'</p><h1>'+esc(strip(CKL.texto(s.title)))+'</h1></header><main class="ci-c">';
 s.blocks.forEach(function(b){h+=bloco(b)});
 R.innerHTML=h+'</main>';R.className=MB?"mb":"";arruma(R);R.setAttribute("data-k",location.hash);
 document.body.classList.add("ck-imp-on");return true}
function some(){document.body.classList.remove("ck-imp-on");var R=document.getElementById("ck-imp");if(R)R.remove()}
addEventListener("beforeprint",function(){try{if(!monta())document.body.classList.remove("ck-imp-on")}catch(e){document.body.classList.remove("ck-imp-on")}});
addEventListener("hashchange",some);
window.__ckImp={monta:monta,imprimir:function(){try{monta()}catch(e){}window.print()}};
})();
