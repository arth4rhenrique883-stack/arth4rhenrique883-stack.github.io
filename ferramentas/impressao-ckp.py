#!/usr/bin/env python3
"""ckp · impressão em preto e branco, sem slides (28/11/2026). Idempotente.

Uso:  python3 ferramentas/impressao-ckp.py   (a partir da raiz do repositório Pages)
Em periodos/primeiro|sexto|oitavo/index.html acrescenta <style data-imp> (só @media print) e um botão
"Imprimir" ao lado do A−/A+. Na impressão: nenhum slide (faixas e figuras de slide), tudo em preto e branco,
alternativas das questões (com a certa marcada) e respostas/comentários abertos. Rodar depois de design-ckp.py/build.
"""
import re, sys, pathlib
RAIZ = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
CSS = r"""@media print{
 #app .sl,#app figure:has(.th),#app .th,#app .slimg,#app .strip{display:none!important}
 #app figure,#app figure *,#app img,#app svg,#app canvas{filter:grayscale(1)!important;-webkit-filter:grayscale(1)!important}
 #app *::before,#app *::after,#app h1,#app h2{filter:grayscale(1)!important}
 html #app mark,html #app mark *{background:#d9d9d9!important;color:#000!important;-webkit-text-fill-color:#000!important}
 html #app .opts{display:block!important}
 html #app .opt{display:grid!important;grid-template-columns:1.6em minmax(0,1fr)!important;width:100%!important;border:0!important;padding:2px 0!important;margin:0!important;font:inherit!important;text-align:left!important;break-inside:avoid}
 html #app .opt b{font-weight:700!important}
 html #app .mcq[data-ok="0"] .opt:nth-child(1) span,html #app .mcq[data-ok="1"] .opt:nth-child(2) span,html #app .mcq[data-ok="2"] .opt:nth-child(3) span,html #app .mcq[data-ok="3"] .opt:nth-child(4) span,html #app .mcq[data-ok="4"] .opt:nth-child(5) span{font-weight:800!important;text-decoration:underline!important}
 html #app .exp[hidden],html #app .out[hidden],html #app .qi .a[hidden],html #app .a[hidden]{display:block!important}
 html #app .exp,html #app .out,html #app .qi .a{margin-top:4px!important;padding-left:10px!important;border-left:2px solid #777!important}
 html #app .opt.ok,html #app .opt.no{box-shadow:none!important;background:none!important}
 .ap-imp{display:none!important}
}
"""
JS = r"""(function(){function poe(){document.querySelectorAll("[data-ap-ctl],.ap-ctl").forEach(function(c){if(c.querySelector(".ap-imp"))return;var b=document.createElement("button");b.type="button";b.className="ap-imp";b.textContent="Imprimir";b.title="Imprime só o texto da apostila, em preto e branco, sem os slides";b.onclick=function(){window.print()};c.appendChild(b);b.style.display=""})}
poe();setInterval(poe,800)})();"""
BLOCO = "<!--imp--><style data-imp>" + CSS + "</style><script data-imp>" + JS + "</script><!--/imp-->\n"
for a in ["primeiro", "sexto", "oitavo"]:
    f = RAIZ / "periodos" / a / "index.html"
    t = f.read_text(encoding="utf-8")
    n = re.sub(r"<!--imp-->.*?<!--/imp-->\s*", "", t, flags=re.S)
    assert "</body>" in n
    n = n.replace("</body>", BLOCO + "</body>", 1)
    if n != t:
        f.write_text(n, encoding="utf-8")
    print(a, "ok")
