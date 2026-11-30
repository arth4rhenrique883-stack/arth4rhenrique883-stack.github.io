# ckp · provas antigas e cliques animados (periodos-v164, 30/11/2026)

Script: `ferramentas/provas-animacoes-ckp.py` (idempotente). Ordem: build/design-ckp.py → **provas-animacoes-ckp.py** → offline.py (trocar a versão do sw.js).
- Aba "Questões para treinar" (p1..p8): origem (já caiu / treino), situação (novas, erradas, acertadas), quantidade 10/20/todas, desempenho por prova (A1/A2), Pular, feedback ao marcar acertei/errei, "Refazer só as erradas", atalhos M, A/E (1/2), P. O mesmo ajuste foi gravado em design-ckp.py.
- Página Questões das apostilas (leitores): barra com progresso, marcação acertei/errei (localStorage `ckp-pv`), filtro Não feitas / Para rever / Acertadas, grupos recolhíveis, numeração Q1…
- Cliques: escala ao pressionar e "pop" ao soltar, acerto/erro nas alternativas, respostas que abrem suavemente; tudo respeita prefers-reduced-motion.
Pendente (se o Arthur quiser): marcar acertei/errei também nas questões dentro do texto da apostila.
