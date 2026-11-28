#!/usr/bin/env python3
"""ckp · impressão final das apostilas (28/11/2026, periodos-v151). Idempotente.

Uso:  python3 ferramentas/impressao-final-ckp.py   (raiz do repositório Pages; rodar DEPOIS de impressao-ckp.py e
      impressao-livro-ckp.py)
Injeta <!--imp3-->…<!--/imp3--> antes de </body> em periodos/primeiro|sexto|oitavo/index.html com:
  impressao-doc.css  (só @media print, fora #ck-imp{display:none})
  impressao-limpa.js (CKL: tira slide, aula, professor do texto, sem mudar o conteúdo médico)
  impressao-doc.js   (monta #ck-imp fora do #app com a apostila inteira; na impressão só ele aparece)
Na tela nada muda. Botão Imprimir e Ctrl+P (beforeprint) usam o mesmo documento.
"""
import re, sys, pathlib
F = pathlib.Path(__file__).resolve().parent
RAIZ = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
css = (F / "impressao-doc.css").read_text(encoding="utf-8")
js = (F / "impressao-limpa.js").read_text(encoding="utf-8").replace('if(typeof module!=="undefined")module.exports=CKL;', "")
js += "\n" + (F / "impressao-doc.js").read_text(encoding="utf-8")
assert "</script" not in js and "</style" not in css
BLOCO = "<!--imp3--><style data-imp3>" + css + "</style><script data-imp3>" + js + "</script><!--/imp3-->\n"
for a in ["primeiro", "sexto", "oitavo"]:
    f = RAIZ / "periodos" / a / "index.html"
    t = f.read_text(encoding="utf-8")
    n = re.sub(r"<!--imp3-->.*?<!--/imp3-->\s*", "", t, flags=re.S)
    i = n.rfind("</body>")
    assert i > 0
    n = n[:i] + BLOCO + n[i:]
    if n != t:
        f.write_text(n, encoding="utf-8")
    print(a, "ok")
