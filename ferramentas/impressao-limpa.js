/* CKL: limpa o texto da apostila para a impressão (sem slides, aula, professor). Sem lookbehind (Safari antigo). */
var CKL=(function(){
var NUM="\\d+(?:\\s*(?:,|e|a|ou|até|–|-|—)\\s*\\d+)*";
var TG="(?:\\u0001\\d+\\u0002)*";
function prot(h){var T=[];h=h.replace(/<[^>]*>/g,function(m){T.push(m);return "\u0001"+(T.length-1)+"\u0002"});return {h:h,T:T}}
function unprot(h,T){return h.replace(/\u0001(\d+)\u0002/g,function(m,i){return T[+i]})}
function plain(h){return h.replace(/\u0001\d+\u0002/g,"")}
function cap1(s){return s.replace(/^((?:\u0001\d+\u0002|["“'(\s])*)([a-zà-ú])/,function(m,a,b){return a+b.toUpperCase()})}
var META=/\bslides?\b|\baulas?\b|\bmateriais\b|\bsemestre\b|\d+º período\b|\bprofess(?:or|ora)\b|\bProf(?:\.ª|ª|a\.|\.)|\bDra?\.\s*[A-ZÀ-Ú]|\bmaterial\b|\bpágs?\.|\bFigura\s*\d|\banotaç(?:ão|ões)(?![\wÀ-ú])/i;
var DROPPART=new RegExp("\\bslides?\\b|\\baulas?\\b|\\b\\d+º semestre\\b|\\b\\d+º período\\b|\\bprofess(?:or|ora)\\b|\\bProf(?:\\.ª|ª|a\\.|\\.)|\\bDra?\\.\\s*[A-ZÀ-Ú]|^\\s*(?:"+TG+")?(?:materia(?:l|is)|págs?\\.|p\\.\\s*\\d|Figura\\s*[\\d-]+|figura d[oa]|anotaç(?:ão|ões)(?: [àa] mão| de aluno| d[oa] alun[oa])?)\\s*(?:"+TG+")?$|^\\s*págs?\\.","i");
/* tags abertas e fechadas no mesmo trecho? (só então dá para apagar o trecho inteiro) */
function bal(s,T){var st=[],ok=true;s.replace(/\u0001(\d+)\u0002/g,function(m,i){var t=T[+i];var mm=/^<\s*(\/)?\s*([a-z0-9]+)/i.exec(t);if(!mm||/\/>$/.test(t)||/^<(br|img|hr|wbr)\b/i.test(t))return;if(mm[1]){if(st.pop()!==mm[2].toLowerCase())ok=false}else st.push(mm[2].toLowerCase())});return ok&&!st.length}
var CT=[];
var INI=/^\s*(?:(?:[oa]s?|n[oa]s?|d[oa]s?|ver|veja|cf\.|e|casos? d[oa]s?|questão d[oa])\s+)?(?:slides?|aulas?|anotaç|material\b|págs?\.|Figura\s*\d|figuras? d[oa]s?\s+(?:slide|aula))/i;
function parens(h){for(var k=0;k<3;k++){h=h.replace(/(\s*)\(([^()]*)\)/g,function(m,sp,c){var pc=plain(c);if(!META.test(pc))return m;
  var c2=c.replace(new RegExp("\\bslides?\\s+"+NUM,"gi"),"slide");var parts=c2.split(/(\s*[;,]\s*)/),keep=[];for(var i=0;i<parts.length;i+=2){var p=parts[i],pp=plain(p);if(/^\s*$/.test(pp)||INI.test(pp)||(DROPPART.test(pp)&&pp.trim().split(/\s+/).length<=4))continue;if(keep.length)keep.push(parts[i-1]||", ");keep.push(p)}
  if(!keep.length){var tg=c.match(/\u0001\d+\u0002/g);return tg&&!bal(c,CT)?tg.join(""):"\u0004"}
  return sp+"("+keep.join("").replace(/^\s*(?:e|ou)\s+/,"")+")"})}return h}
var FEM={a:"o",A:"O",da:"do",Da:"Do",na:"no",Na:"No",pela:"pelo",Pela:"Pelo","à":"ao","À":"Ao",numa:"num",uma:"um",Uma:"Um",desta:"deste",dessa:"desse",Desta:"Deste",esta:"este",Esta:"Este",nessa:"nesse",nesta:"neste",cada:"cada",Cada:"Cada"};
var PLU={os:"o",Os:"O",nos:"no",Nos:"No",dos:"do",Dos:"Do",aos:"ao",Aos:"Ao",pelos:"pelo",Pelos:"Pelo",estes:"este",esses:"esse",Estes:"Este",Esses:"Esse",dois:"o",todos:"o",Todos:"O",nesses:"nesse",nestes:"neste",desses:"desse",destes:"deste"};
var VIRR={"são":"é","têm":"tem","vêm":"vem","dão":"dá","estão":"está","trazem":"traz","dizem":"diz","fazem":"faz","põem":"põe","veem":"vê","contêm":"contém","mantêm":"mantém","reúnem":"reúne","seguem":"segue"};
var NOVERB=/^(sem|também|quem|bem|além|porém|nem|cem|em|hem|ontem|homem|ordem|margem|imagem|origem|viagem|contagem|abordagem|passagem|mensagem|hemorragem)$/i;
function sing(w){if(VIRR[w])return VIRR[w];if(NOVERB.test(w))return w;if(/am$/.test(w))return w.slice(0,-1);if(/em$/.test(w))return w.slice(0,-1);return w}
/* sujeito "o slide/os slides/a aula/o professor..." vira "o texto"; "aula" vira "apostila" */
function termos(h){
 var N="(?:\\s+"+NUM+")?";
 h=h.replace(new RegExp("\\b(segundo|conforme|de acordo com|como (?:mostra|diz|indica|ensina|lembra|pede|manda|define)|como n[oa]|pel[oa]|na visão d[oa]|no entender d[oa])\\s+(?:(?:[oa]s?|d[oa]s?)\\s+)?(?:anotaç(?:ão|ões)\\s+(?:[àa] mão\\s+)?(?:n|d)[oa]s?\\s+)?(?:slides?|aulas?|professora?|material)"+N+"(?:\\s+d[oa]\\s+(?:aula|professora?))?(?=\\s*[,.;:?!)\\u0001]|\\s|$)","gi"),function(){return "\u0004"});
 h=h.replace(/\b(prova|provas|gabarito)\s+(?:d[oa]|dest[ae]|dess[ae])\s+(?:professora?|disciplina)\b/gi,"$1");
 h=h.replace(/\b(prova|provas|gabarito|A1|A2|A3|questão)\s+d[oa]\s+[A-ZÀ-Ú][a-zà-ú]+(?:\s+(?:d[aeo]s?\s+)?[A-ZÀ-Ú][a-zà-ú]+)*/g,"$1");
 h=h.replace(/\s*\b(?:dit[oa]s?|vist[oa]s?|comentad[oa]s?|falad[oa]s?|mostrad[oa]s?|exibid[oa]s?)\s+em\s+aula\b/gi,"").replace(/\s+em\s+aula\b/gi,"").replace(/\s+(?:de|da)\s+aula\b(?!\s+d)/gi,function(m){return ""});
 h=h.replace(/\b(Revis\w*|Rever|Reveja)\s+n[oa]s?\s+(?:material|materiais|slides?|aula)\b/gi,"$1");
 h=h.replace(new RegExp("(anotaç(?:ão|ões)|figuras?|fotos?|imagens?|desenhos?|esquemas?|fluxogramas?|tabelas?|quadros?|gráficos?|radiografias?|mapas?|setas?|legendas?|marcaç(?:ão|ões)|questão|questões|gabarito)((?:\\s+(?:[àa] mão|d[ae]\\s+[\\wÀ-ú-]+|[A-ZÀ-Ú][\\wÀ-ú/-]*(?:\\s+\\d{4})?))*)\\s+(?:n|d)[oa]s?\\s+slides?"+N,"g"),"$1$2");
 h=h.replace(new RegExp("\\b(o|O|no|No|do|Do|ao|Ao|pelo|Pelo|num|um|Um|neste|nesse|deste|desse|Neste|Nesse|este|esse|Este|Esse|cada|Cada|mesmo|último|primeiro|próprio)(\\s+(?:\\u0001\\d+\\u0002\\s*)*)slide"+N+"\\b","g"),"$1$2texto");
 h=h.replace(new RegExp("\\b(os|Os|nos|Nos|dos|Dos|aos|Aos|pelos|Pelos|estes|esses|Estes|Esses|dois|todos|Todos|nesses|nestes|desses|destes)(\\s+(?:\\u0001\\d+\\u0002\\s*)*)(?:\\d+\\s+)?slides"+N+"(?:\\s+(seguintes|finais|iniciais))?(\\s+([a-zà-úâêôãõç]+))?","g"),function(m,a,g,adj,sp,w){return PLU[a]+g+"texto"+(sp?" "+(a==="os"||a==="Os"?sing(w):w):"")});
 h=h.replace(/\s*\b(?:d[oa]|pel[oa])\s+própri[oa]\s+professora?\b/g,"").replace(/\b([Oo])\s+próprio\s+professor\b/g,"$1 texto").replace(/\b([Aa])\s+própria\s+professora\b/g,function(m,a){return FEM[a]+" texto"});
 h=h.replace(/\b(o|O|do|Do|no|No|ao|Ao|pelo|Pelo|deste|Deste|desse|este|Este)(\s+(?:\u0001\d+\u0002\s*)*)professor\b(?!es)/g,"$1$2texto");
 h=h.replace(/\b(a|A|da|Da|na|Na|pela|Pela|à|À|desta|Desta|dessa|esta|Esta)(\s+(?:\u0001\d+\u0002\s*)*)professora\b(?!s)/g,function(m,a,g){return FEM[a]+g+"texto"});
 h=h.replace(/\b(o|O|do|Do|no|No|pelo|Pelo)(\s+(?:\u0001\d+\u0002\s*)*)material d[ao] turma\b/g,"$1$2texto");
 h=h.replace(/\b(O|o)\s+material\s+(?=(?:lista|divide|dá|indica|contraindica|usa|não|organiza|define|chama|cita|descreve|recomenda|mostra|traz|apresenta|resume|destaca|reúne|separa|classifica|considera|diz|fala|manda)(?![\wÀ-ú]))/g,"$1 texto ");
 h=h.replace(/\baula\s+(\d+)\b/g,"parte $1").replace(/\bAula\s+(\d+)\b/g,"Parte $1");
 h=h.replace(/\b([Aa])ula(s?) de (educação física|natação|dança|música|inglês|reforço|direção)\b/g,"$1\u0005$2 de $3");
 h=h.replace(/\baulas\b/g,"apostilas").replace(/\bAulas\b/g,"Apostilas").replace(/\baula\b/g,"apostila").replace(/\bAula\b/g,"Apostila").replace(/\u0005/g,"ula");
 /* "slide N" solto (listas de prova, "veja slide 3") some; "slide(s)" solto vira "texto" */
 h=h.replace(new RegExp("(?:\\s*[,;]\\s*|\\s+e\\s+|\\s+)?"+TG+"\\bslides?\\s+"+NUM+TG,"gi"),"");
 h=h.replace(/\bslides?\b/g,"texto").replace(/\bSlides?\b/g,"Texto");
 return h}
var PRE="(?:[AO]s?\\s+|Na\\s+|No\\s+|Nas\\s+|Nos\\s+)?";
var VIS=new RegExp("^\\s*"+TG+"\\s*"+PRE+"(?:primeir[ao]s?\\s+|últim[ao]s?\\s+|segund[ao]\\s+)?(?:figura|foto|fotografia|imagem|desenho|esquema|ilustração|radiografia|tomografia|gráfico|mapa|vídeo|fotos|figuras|imagens|desenhos|vídeos|tabela)s?\\s+(?:"+NUM+"\\s+)?(?:d[oa]s?|n[oa]s?)\\s+(?:slides?|aulas?)\\b(?:\\s+"+NUM+")?[^:]*?\\b(?:mostra|mostram|ilustra|ilustram|exibe|exibem|traz|trazem|apresenta|apresentam|é|são|compara|comparam|rotula|marca|resume|destaca|representa|representam)\\b\\s*","i");
var VIS2=new RegExp("^\\s*"+TG+"\\s*(?:[OA]s?\\s+)?slides?(?:\\s+"+NUM+")?\\s+(?:mostra|mostram|ilustra|ilustram|exibe|exibem|é uma?|são|traz(?:em)?\\s+(?:a |as |uma |duas |três )?(?:foto|imagem|figura|radiografia|tomografia|fotos|imagens|figuras)|apresenta(?:m)?\\s+(?:a |uma )?(?:foto|imagem|figura))\\b\\s*","i");
var DEL=/\babre o slide\b|\bslide original\b|\bse vierem slides\b|\bquando você mandar\b|\bslides já estão\b|\bde fora d[oa]s? (?:aula|slides?)\b|\banotações à mão\b|\bTópico sem aula\b|\bsem slides? d[ae]\b|\bnão é desenvolvid\w* nos slides\b|\bagradecimento\b.*\bslide|\bslide\b.*\bagradecimento\b|\bdon[ao] do arquivo\b|\barquivo d[oa] (?:aluno|aluna|professor|professora|turma)\b|\bresumo da turma\b|\bpasta d[oa]s?\b.*\bslides?\b|\bnão há (?:slides?|aulas?)\b|\bdo Drive\b|\bvocê mandou\b|\bfaixa de miniaturas\b|\bmaterial d[ao] turma:/i;
var REV=/^\s*(?:\u0001\d+\u0002)*\s*(?:Revis(?:e|ar|ão)|Rever|Reveja|Revisar|Veja|Ver|Confira|Compare|Releia|Volte)\b[^.]*\b(?:slides?|aulas?|material)\b/i;
function frases(h,T){var out=[],re=/[^.!?]+(?:[.!?]+["”»)\u0001\d\u0002]*|$)\s*/g,m,any=false;var src=h;
 var L=src.match(re)||[src];
 L.forEach(function(s){var p=plain(s).trim();
  if(!p){out.push(s);return}
  if((DEL.test(p)||REV.test(p))&&bal(s,T)){any=true;return}
  var v=VIS.exec(s)||VIS2.exec(s);
  if(v){var rest=s.slice(v[0].length);
   if(/:/.test(plain(rest))&&/^(?:\u0001\d+\u0002)*\s*(?:[oa]s?|um|uma|uns|umas|isso|isto|essa|esse|esses|essas|dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez)\b/i.test(rest)){rest=rest.replace(/^((?:\u0001\d+\u0002)*\s*)(?:isso|isto|essa|esse|esses|essas)\s+/i,"$1");out.push(cap1(rest));any=true;return}
   if(bal(s,T)){any=true;return}}
  out.push(s)});
 return any?out.join(""):h}
function arruma(h){
 h=h.replace(/\s*,\s*\u0004\s*,\s*/g," ").replace(/\s*,\s*\u0004(?=\s*(?:\u0001\d+\u0002)*\s*[.;:?!)]|\s*$)/g,"");
 h=h.replace(/(^|[.!?]\s+)((?:\u0001\d+\u0002)*)\u0004+\s*,?\s*((?:\u0001\d+\u0002)*)([a-zà-ú])/g,function(m,a,t,u,c){return a+t+u+c.toUpperCase()});
 h=h.replace(/(^|[.!?]\s+)((?:\u0001\d+\u0002)*)\u0004+\s*,\s*/g,"$1$2");
 h=h.replace(/\s*\u0004+\s*/g," ");
 h=h.replace(/[ \t]{2,}/g," ").replace(/\s+([,.;:!?)])/g,"$1").replace(/\(\s+/g,"(").replace(/,\s*,/g,",").replace(/([(:;])\s*,\s*/g,"$1 ").replace(/\(\s*\)/g,"").replace(/,\s*([.;:!?)])/g,"$1").replace(/\.\s*\./g,".").replace(/:\s*\./g,".").replace(/\s+\./g,".");
 return h.replace(/^\s+/,"")}
function texto(html){if(typeof html!=="string"||!html)return html;
 html=html.replace(/<span class="slx"[^>]*>([\s\S]*?)<\/span>/g,"$1").replace(/<span class="sr"[^>]*>([\s\S]*?)<\/span>/g,"$1");
 var P=prot(html),h=P.h;CT=P.T;var up=/^[^a-zà-ú]*[A-ZÀ-Ú]/.test(plain(h));
 h=parens(h);
 h=frases(h,P.T);
 h=termos(h);
 h=parens(h);
 h=arruma(h);if(up)h=cap1(h);
 return unprot(h,P.T)}
var NAME=/\s*,?\s*(?:ministrad[ao]s?\s+)?(?:pel[ao]s?\s+|d[aoe]s?\s+|com\s+[ao]s?\s+|e\s+|versão\s+d[oa]\s+)?(?:Prof(?:\.\s*ª|ª|a\.|\.)|Dra?\.)\s*[A-ZÀ-Ú][\wÀ-ú'’-]*\.?(?:\s+(?:d[aeo]s?\s+|e\s+)?[A-ZÀ-Ú][\wÀ-ú'’-]*\.?)*/g;
function nomes(h){if(typeof h!=="string")return h;return h.replace(NAME,"").replace(/\s+([,.;:)])/g,"$1").replace(/,\s*,/g,",").replace(/\(\s*,\s*/g,"(")}
function tudo(h){return texto(nomes(h))}
return {texto:tudo,plain:function(h){return h.replace(/<[^>]*>/g,"")}}})();
if(typeof module!=="undefined")module.exports=CKL;
