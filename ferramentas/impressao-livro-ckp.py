#!/usr/bin/env python3
"""ckp · impressão tipo livro-texto A4, sem citações de slides (28/11/2026). Idempotente.

Uso:  python3 ferramentas/impressao-livro-ckp.py   (raiz do repositório Pages; rodar DEPOIS de impressao-ckp.py)
Acrescenta <style data-imp2> (só @media print) e <script data-imp2> em periodos/primeiro|sexto|oitavo/index.html.
Tela não muda. Na impressão: Merriweather 10,5pt / Lato nos títulos, justificado com hifenização, margens A4,
numeração de página, sem citações de slide (o script limpa "(slide N)", "(aula: X)" no beforeprint e desfaz no afterprint).
"""
import re, sys, pathlib
RAIZ = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
CSS = r"""@media print{
 @page{size:A4;margin:20mm 19mm 22mm 19mm;@bottom-center{content:counter(page);font:400 8.5pt Lato,Arial,sans-serif;color:#444;vertical-align:top;padding-top:5mm}}
 html body #app{font-family:Merriweather,Georgia,"Times New Roman",serif!important;font-size:10.5pt!important;line-height:1.4!important;color:#000!important}
 html body #app :is(p,li,td,th,.a,.out,.exp,.opt span){font-family:Merriweather,Georgia,serif!important;font-size:10.5pt!important;line-height:1.4!important}
 html body #app p{margin:0 0 2.2mm!important;text-align:justify;hyphens:auto;-webkit-hyphens:auto;orphans:3;widows:3;max-width:none!important}
 html body #app li{margin:0 0 1mm!important;text-align:justify;hyphens:auto}
 html body #app :is(ul,ol){margin:0 0 2.5mm!important;padding-left:6mm!important}
 html body #app :is(article,.head,section){max-width:none!important;width:auto!important;margin:0!important;padding:0!important}
 html body #app article>*:first-child{margin-top:0!important}
 html body #app :is(h1,h2,h3,h4,.kick,.sub,b.t,.pro-tempo){font-family:Lato,Arial,sans-serif!important;color:#000!important}
 html body #app h1{font-size:19pt!important;line-height:1.15!important;margin:0 0 2mm!important;font-weight:800!important}
 html body #app h2{font-size:13pt!important;line-height:1.2!important;margin:6mm 0 2mm!important;padding:0 0 1mm!important;border:0!important;border-bottom:.4pt solid #888!important;font-weight:800!important}
 html body #app h3{font-size:11pt!important;line-height:1.2!important;margin:4mm 0 1.5mm!important;font-weight:700!important}
 html body #app :is(h1,h2,h3,h4,.kick,b.t){break-after:avoid!important;page-break-after:avoid!important}
 html body #app h2+*,html body #app h3+*{break-before:avoid!important}
 html body #app .head{margin:0 0 4mm!important;padding:0 0 2mm!important;border-bottom:.8pt solid #000!important}
 html body #app .head .kick{font-size:8pt!important;letter-spacing:.14em;text-transform:uppercase;margin:0 0 1mm!important}
 html body #app .head .sub,html body #app .head .pro-tempo{font-size:8.5pt!important;margin:0 0 1mm!important;color:#333!important}
 html body #app :is(.bar,.pages,.toc,.modo,.ap-ctl,.pager,.endbar,.ap-dica,.ap-rate,.btn2,.ap-rap-aviso,.src-sl,.slx,button.sr,span.sr,.zb){display:none!important}
 html body #app :is(.box,.upd,.div,.dv,.law,.trap,.lance,.case,.qi,.qz,.tw){margin:2.5mm 0!important;padding:2mm 3mm!important;border:.5pt solid #888!important;border-left:2pt solid #444!important;border-radius:0!important;break-inside:avoid;page-break-inside:avoid}
 html body #app .box :is(p,li){margin-bottom:1.2mm!important;font-size:9.8pt!important}
 html body #app .box>b.t{display:block;font-size:8.5pt!important;letter-spacing:.06em;text-transform:uppercase;margin:0 0 1mm!important}
 html body #app :is(.qi,.qz,.tw,.case){break-inside:auto;page-break-inside:auto}
 html body #app :is(.qi,.case)>*{break-inside:avoid}
 html body #app :is(table){width:100%!important;border-collapse:collapse!important;margin:2.5mm 0!important;font-size:9.5pt!important}
 html body #app :is(th,td){padding:1mm 2mm!important;border:.4pt solid #888!important;text-align:left!important;hyphens:auto}
 html body #app figure{margin:3mm 0!important;break-inside:avoid}
 html body #app figure img,html body #app figure svg{max-width:100%!important;height:auto!important}
 html body #app figcaption{font-size:8.5pt!important;margin-top:1mm!important}
 html body #app .src{font-size:8pt!important;margin:1mm 0 0!important;line-height:1.3!important;color:#333!important}
 html body #app .src a{color:#000!important}
 html body #app :is(div,p,span,section,li):empty{display:none!important}
 html body #app .box.sp-fold>:not(b.t){display:block!important}
 html body #app article.pa+article.pa{break-before:auto!important;margin-top:3mm!important}
 html body #app article.pa:empty{display:none!important}
 html body #app .q,html body #app .qi .q{font-size:10.5pt!important;font-weight:700!important;line-height:1.4!important;margin:1mm 0 2mm!important}
 html body #app .qi>*:nth-child(-n+2){break-after:avoid!important}
 html body #app :is(.box,.qi,.case) :is(b.t,.kick)::after,html body #app .sp-fold>b.t::after,html body #app .sp-fold>b.t::before{content:none!important;display:none!important}
 html body #app .home,html body #app .disc{display:none!important}
}

"""
JS = r"""(function(){
var log=[];
function tv(t,v){log.push(function(o){return function(){t.nodeValue=o}}(t.nodeValue));t.nodeValue=v}
function rm(b){var p=b.parentNode,nx=b.nextSibling;log.push(function(){p.insertBefore(b,nx)});b.remove()}
function sub(b,txt){var t=document.createTextNode(txt),p=b.parentNode,nx=b.nextSibling;b.replaceWith(t);log.push(function(){t.remove();p.insertBefore(b,nx)})}
function limpa(){var A=document.getElementById("app");if(!A)return;
 A.querySelectorAll("button.sr,span.sr,span.slx").forEach(function(b){
  if(!b.parentNode||!/^slides?\b/i.test(b.textContent.trim()))return;
  var pt=b.previousSibling,nt=b.nextSibling;pt=pt&&pt.nodeType===3?pt:null;nt=nt&&nt.nodeType===3?nt:null;
  if(nt){var m=/^(\s+(?:a|e)\s+\d+|\s*[–-]\s*\d+|,\s*\d+(?:\s*[–-]\s*\d+)?)+/.exec(nt.nodeValue);if(m)tv(nt,nt.nodeValue.slice(m[0].length))}
  var nv=nt?nt.nodeValue:"";
  if(pt&&/\(\s*$/.test(pt.nodeValue)&&/^\s*\)/.test(nv)){tv(pt,pt.nodeValue.replace(/\s*\(\s*$/,""));tv(nt,nv.replace(/^\s*\)/,""));rm(b)}
  else if(pt&&/\b[oO]\s+$/.test(pt.nodeValue)){tv(pt,pt.nodeValue.replace(/\b([oO])\s+$/,function(x,c){return (c==="O"?"A":"a")+" aula "}));rm(b)}
  else if(pt&&/\b(?:do|no|ao|pelo)\s+$/.test(pt.nodeValue)){tv(pt,pt.nodeValue.replace(/\b(do|no|ao|pelo)\s+$/,function(x,p){return {do:"da",no:"na",ao:"à",pelo:"pela"}[p]+" aula "}));rm(b)}
  else sub(b,"a aula");
 });
 var w=document.createTreeWalker(A,NodeFilter.SHOW_TEXT),ns=[],n;while(n=w.nextNode())ns.push(n);
 var NUM="\\d+(?:\\s*(?:a|e|–|-|,)\\s*\\d+)*";
 var R1=new RegExp("\\s*\\(\\s*slides?\\s+"+NUM+"(?:\\s*[,;:]\\s*([^)]+))?\\)","gi"),R2=new RegExp("\\b(slides?)\\s+"+NUM,"gi");
 ns.forEach(function(t){var v=t.nodeValue,o=v;
  v=v.replace(/\s*·\s*\d+\s+slides?\b/gi,"");
  v=v.replace(/\s*\((?:aula|aulas)\s*:[^)]*\)/gi,"").replace(/\s*\(aulas?(?:\s+d[eao]s?\s[^)]*)?\)/gi,"");
  v=v.replace(R1,function(x,g){return g?" ("+g.trim()+")":""});
  v=v.replace(R2,"$1");
  v=v.replace(/\b(S|s)lides\b/g,function(x,c){return c+"-materiais"}).replace(/\b(S|s)lide\b/g,function(x,c){return c+"-material"}).replace(/\b([SsMm])-materiais\b/g,function(x,c){return c==="S"?"Materiais":"materiais"}).replace(/\b([SsMm])-material\b/g,function(x,c){return c==="S"?"Material":"material"});
  if(v!==o)tv(t,v)});
}
function parens(){var A=document.getElementById("app");if(!A)return;var w=document.createTreeWalker(A,NodeFilter.SHOW_TEXT),ns=[],n;while(n=w.nextNode())ns.push(n);
 ns.forEach(function(t){var v=t.nodeValue;if(/\(\s*\)/.test(v))tv(t,v.replace(/\s*\(\s*\)/g,""));
  var x=t.nextSibling;if(x&&x.nodeType===3&&/\(\s*$/.test(t.nodeValue)&&/^\s*\)/.test(x.nodeValue)){tv(t,t.nodeValue.replace(/\s*\(\s*$/,""));tv(x,x.nodeValue.replace(/^\s*\)/,""))}})}
addEventListener("beforeprint",function(){log=[];limpa();parens()});
addEventListener("afterprint",function(){while(log.length)log.pop()()});
})();"""
BLOCO = "<!--imp2--><style data-imp2>" + CSS + "</style><script data-imp2>" + JS + "</script><!--/imp2-->\n"
for a in ["primeiro", "sexto", "oitavo"]:
    f = RAIZ / "periodos" / a / "index.html"
    t = f.read_text(encoding="utf-8")
    n = re.sub(r"<!--imp2-->.*?<!--/imp2-->\s*", "", t, flags=re.S)
    assert "</body>" in n
    n = n.replace("</body>", BLOCO + "</body>", 1)
    if n != t:
        f.write_text(n, encoding="utf-8")
    print(a, "ok")
