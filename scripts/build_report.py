"""Build the four-page report only from a COMPLETE measured benchmark."""
import json
import sys
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,KeepTogether
from reportlab.graphics.shapes import Drawing,Rect,String,Line,Polygon

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'deliverables';OUT.mkdir(exist_ok=True)
BENCH=ROOT/'results/benchmark'
if not BENCH.exists():BENCH=ROOT/'results/reference'
summary=json.loads((BENCH/'summary.json').read_text(encoding='utf-8'))
raw=[json.loads(s) for s in (BENCH/'raw.jsonl').read_text(encoding='utf-8').splitlines() if s]
cases={c['id']:c for c in [json.loads(s) for s in (ROOT/'tests.jsonl').read_text(encoding='utf-8').splitlines()]}
if len(raw)!=304 or len(summary)!=4 or any(s['n_cases']!=40 or s['n_runs']!=60 for s in summary):
    raise SystemExit('Refusing to publish an incomplete benchmark as a final report.')
env=json.loads((ROOT/'results/environment.json').read_text(encoding='utf-8'))
FONT=Path('C:/Windows/Fonts')
if (FONT/'arial.ttf').exists():
    pdfmetrics.registerFont(TTFont('Body',str(FONT/'arial.ttf')))
    pdfmetrics.registerFont(TTFont('BodyBold',str(FONT/'arialbd.ttf')))
    pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='Body',boldItalic='BodyBold')
else:
    pdfmetrics.registerFontFamily('Helvetica',normal='Helvetica',bold='Helvetica-Bold')
    # Linux users can install Arial-compatible fonts, or replace these names.
    FONT=None
body='Body' if FONT else 'Helvetica';bold='BodyBold' if FONT else 'Helvetica-Bold'
GREEN=colors.HexColor('#173e2c');LIGHT=colors.HexColor('#e8f1e7');GRAY=colors.HexColor('#50635a')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='B',fontName=body,fontSize=9.4,leading=13.2,spaceAfter=7,textColor=GREEN))
styles.add(ParagraphStyle(name='SmallB',parent=styles['B'],fontSize=8.1,leading=10.6,spaceAfter=5))
styles.add(ParagraphStyle(name='H',fontName=bold,fontSize=17,leading=21,spaceAfter=12,textColor=GREEN))
styles.add(ParagraphStyle(name='Sub',fontName=bold,fontSize=11,leading=14,spaceBefore=8,spaceAfter=6,textColor=GREEN))
styles.add(ParagraphStyle(name='TitleB',fontName=bold,fontSize=27,leading=31,spaceAfter=12,textColor=GREEN))

def p(t,style='B'):return Paragraph(t,styles[style])
def pct(x):return '-' if x is None else f'{100*x:.0f} %'
def dec(x,n=1):return '-' if x is None else f'{x:.{n}f}'
def table(rows,widths,small=False):
    formatted=[[p(str(c),'SmallB') for c in row] for row in rows]
    t=Table(formatted,colWidths=widths,hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),LIGHT),('FONTNAME',(0,0),(-1,0),bold),
        ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),
        ('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),
        ('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),.7,GREEN),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f6f8f6')]),
        ('LINEBELOW',(0,1),(-1,-1),.3,colors.HexColor('#cedacf'))]))
    return t

def architecture():
    d=Drawing(510,132)
    boxes=[(0,77,105,42,['Corpus 37 chunks','BGE dense']),
           (135,77,105,42,['Top 5 dense','aux niveaux 1-3']),
           (270,77,105,42,['Même LLM','ReAct / plan N3']),
           (405,77,105,42,['4 outils validés','Stock + calcul']),
           (270,7,105,42,['Traces JSONL','Tests + métriques']),
           (405,7,105,42,['Confirmation UI','Commande SQLite'])]
    for x,y,w,h,lines in boxes:
        d.add(Rect(x,y,w,h,rx=5,fillColor=LIGHT,strokeColor=GREEN,strokeWidth=.5))
        for i,line in enumerate(lines):d.add(String(x+w/2,y+h-15-i*13,line,fontName=body,fontSize=8.3,textAnchor='middle',fillColor=GREEN))
    def arrow(x1,y1,x2,y2):
        d.add(Line(x1,y1,x2,y2,strokeColor=GREEN,strokeWidth=1))
        if y1==y2:d.add(Polygon([x2,y2,x2-5,y2+3,x2-5,y2-3],fillColor=GREEN,strokeColor=GREEN))
        else:d.add(Polygon([x2,y2,x2-3,y2+5,x2+3,y2+5],fillColor=GREEN,strokeColor=GREEN))
    arrow(105,98,135,98);arrow(240,98,270,98);arrow(375,98,405,98)
    arrow(322,77,322,49);arrow(457,77,457,49)
    return d

def header(canvas,doc):
    w,h=A4
    canvas.setStrokeColor(GREEN);canvas.setLineWidth(2);canvas.line(42,h-32,w-42,h-32)
    canvas.setFont(body,8);canvas.setFillColor(GRAY)
    canvas.drawString(42,h-23,'MINEUR IA GÉNÉRATIVE 2026  /  PARCOURS TEXTE')
    canvas.drawString(42,24,'SEITZ Baptiste - BOUGRO Victor  |  Anti-Waste Chef')
    canvas.drawRightString(w-42,24,f'{doc.page} / 4')

story=[]
story += [p('Anti-Waste Chef','TitleB'),p('Lire, agir et justifier chaque étape','H'),
 p('Baptiste Seitz - Victor Bougro<br/>Mineur IA générative 2026 - Parcours Texte - Révision du projet'),
 p('1. Cas d’usage et architecture','Sub'),
 p('Assistant en anglais : répondre sur un corpus culinaire, recommander une recette selon les stocks et les dates, adapter les portions et préparer une commande simulée. La date du stock est figée au 20 novembre 2026. Aucune commande réelle, donnée personnelle ou API payante n’est utilisée.'),
 architecture(),
 p('2. Conception et progression','Sub'),
 p('30 recettes originales créées avec assistance d’IA et 7 fiches de règles : chaque recette forme un chunk entier. BGE-small-en-v1.5 (384 dimensions, ONNX/CPU) produit les embeddings ; le cosinus NumPy classe les 37 chunks. Le maximum mesuré de 75 tokens reste sous la limite de 512. Le stock, séparé du corpus, est lu exclusivement par outil. Qwen2.5-1.5B-Instruct Q4_K_M et llama.cpp b13269 sont communs aux niveaux.'),
 table([['Niveau','Système disponible','Contribution évaluée'],
 ['0','LLM seul, sans corpus ni outil','Référence non ancrée'],
 ['1','Top 5 dense + citations ; contrôles de périmètre','Questions documentaires'],
 ['2','Même RAG + agent ReAct et 4 outils','Calcul, recommandation et commande'],
 ['3','Même dense + plan explicite puis exécution','Preuves avant réponse ; appels LLM']], [40,251,220]),
 p('Les niveaux 1-3 partagent un routage lexical prudent : clarification si recette/portions manquent pour une action, refus du hors-sujet et abstention sur les catégories explicitement absentes du corpus. Une question documentaire ne possède aucune capacité d’action. Ces contrôles peuvent produire une réponse sans appel LLM ; leur succès n’est pas attribué au seul modèle.','SmallB'),
 p('La boucle Python, la validation des actions, le calcul Decimal et le correcteur sont écrits sans framework d’agent. Les quatre niveaux restent accessibles dans Streamlit et eval.py. L’aide de l’IA à la réalisation est déclarée.','SmallB')]

def mean_calls(level,category):
    selected=[r for r in raw if r['level']==level and r['category']==category and r['trial']==0 and r.get('suite','core')=='core']
    return sum(sum('raw' in step for step in r['steps']) for r in selected)/len(selected)

story += [PageBreak(),p('3. Protocole et résultats','H'),
 p('Les 40 cas principaux restent identiques : 20 questions documentaires, 5 absentes, 10 tâches et 5 ambiguës/hors sujet. Trois graines (42, 43, 44) pour les tâches donnent 240 exécutions. Huit cas supplémentaires, séparés du tableau principal, ajoutent quatre stocks anti-gaspillage testés trois fois, deux clarifications et deux questions : 304 exécutions au total. Chaque essai dispose d’un stock et d’une base SQL vierges.','SmallB'),
 table([['Niv.','R@5','MRR','Exact.¹','Abst.','Tâches','pass³','Tokens','Lat. s']]+
 [[str(s['level']),pct(s['recall_at_5']),dec(s['mrr'],2),pct(s['accuracy']),pct(s['abstention']),pct(s['task_success']),pct(s['pass3']),dec(s['tokens_per_request'],0),dec(s['latency_s'])] for s in summary],
 [30,48,42,52,48,53,48,60,55]),
 p('Recall@5 et MRR : 30 cas avec source attendue. ¹ Exactitude : règles explicites de relations quantité/unité/ingrédient et de négations, pas un juge LLM. Abstention : refus visible sans estimation inventée ; un ratio documenté 1:1 ne provoque plus un rejet automatique. Tâches : outils, quantités indépendantes et état SQL après événement utilisateur explicite. pass³ exige trois réussites. Moyennes tokens/latence : 40 premiers essais, politiques sans LLM incluses.','SmallB'),
 table([['Niv.','Clarif./refus (5 cas)','Preuves vérifiées²','Recommandations (12 essais)']]+
 [[str(s['level']),pct(s['behavior_success']),pct(s['faithfulness_verified']),pct(s['recommendation_success'])] for s in summary], [35,154,150,172]),
 p('² Vérification indépendante de chaque phrase affichée : son texte doit être un passage exact de sa propre source citée. C’est une borne prudente de fidélité, pas une mesure sémantique complète : une paraphrase correcte reste non vérifiée ; une citation exacte peut être hors sujet. L’exactitude est donc mesurée séparément. Les audits conservent les phrases, sources et décisions ; les champs de jugement humain restent null.','SmallB'),
 p('Extension unique : planifier puis exécuter','Sub'),
 p('Les traces du niveau 2 initial montrent des réponses contraires aux règles citées et des propositions déclenchées pour une simple question. Le routage est corrigé en commun. Au niveau 3, le modèle produit un plan de preuves (IDs de passages) ou d’actions ; le code valide puis exécute ce plan. Il cite le petit chunk complet autour des passages choisis pour conserver étapes et conditions. Le dense reste identique : aucun BM25, mémoire ou deuxième agent n’est ajouté.'),
 p(f"Sur les mêmes cas, l’exactitude N2/N3 est {pct(summary[2]['accuracy'])}/{pct(summary[3]['accuracy'])}, les réponses entièrement vérifiées {pct(summary[2]['faithfulness_verified'])}/{pct(summary[3]['faithfulness_verified'])}, le pass³ {pct(summary[2]['pass3'])}/{pct(summary[3]['pass3'])}. Appels LLM par tâche : {mean_calls(2,'task'):.1f}/{mean_calls(3,'task'):.1f}. Coûts moyens : {dec(summary[2]['tokens_per_request'],0)}/{dec(summary[3]['tokens_per_request'],0)} tokens et {dec(summary[2]['latency_s'])}/{dec(summary[3]['latency_s'])} s. Voir extension_analysis.json par catégorie ; ces mesures ne prouvent pas un gain universel.",'SmallB')]

# Trace-backed failures motivating the changes, plus a remaining final failure.
keys=['accuracy','abstention','task_success','behavior_success','faithfulness_verified']
failed=[r for r in raw if r['trial']==0 and r.get('suite','core')=='core' and any(r['metrics'].get(k) is False for k in keys)]
chosen=[];used=set()
experiments=[('before_revision',2,'qa11','Initial'),
             ('planning_prototype',3,'qa01','Prototype du rôle'),('planning_sentence_prototype',3,'qa02','Prototype par phrase')]
for folder,level,cid,stage in experiments:
    path=ROOT/'results'/folder/'raw.jsonl'
    archived=[json.loads(s) for s in path.read_text(encoding='utf-8').splitlines()] if path.exists() else []
    hit=next((r for r in archived if r['level']==level and r['case_id']==cid and r['trial']==0),None)
    if hit:
        chosen.append(dict(hit,experiment_stage=stage,source_archive='results/'+folder+'/raw.jsonl'));used.add(cid)
hit=next((r for r in failed if r['level']==2 and r['case_id']=='qa05'),None)
if hit:chosen.append(dict(hit,experiment_stage='Final',source_archive=str(BENCH.relative_to(ROOT))+'/raw.jsonl'));used.add('qa05')
hit=next((r for r in failed if r['level']==3 and r['case_id']=='qa19'),None)
if hit:chosen.append(dict(hit,experiment_stage='Final',source_archive=str(BENCH.relative_to(ROOT))+'/raw.jsonl'));used.add('qa19')
for cat,level in [('unanswerable',0),('task',0),('answerable',1),('answerable',2),('answerable',3),('ambiguous',0)]:
    hit=next((r for r in failed if r['category']==cat and r['level']==level and r['case_id'] not in used),None)
    if hit and len(chosen)<5:chosen.append(hit);used.add(hit['case_id'])
for r in failed:
    if len(chosen)<5 and r['case_id'] not in used:chosen.append(r);used.add(r['case_id'])
if len(chosen)!=5:raise SystemExit('Five distinct real failures are required.')
(OUT/'failure_selection.json').write_text(json.dumps(chosen,indent=2,ensure_ascii=False),encoding='utf-8')
story += [PageBreak(),p('4. Analyse de cinq échecs réels','H')]
story += [p('Les phases sont indiquées : les traces initiales/prototypes expliquent les corrections ; le tableau précédent utilise seulement la configuration finale.','SmallB')]
for i,r in enumerate(chosen,1):
    c=cases[r['case_id']]
    if r.get('experiment_stage')=='Initial' and r['case_id']=='qa11':
        expected='Râper et presser les courgettes, sans préparer de courses.'
        diagnosis='La question est transformée en action pour deux personnes, sans demande de portions. Le routage et les capacités par intention bloquent désormais cette action.'
    elif r.get('experiment_stage')=='Initial' and r['case_id']=='qa19':
        expected='Exiger le contrôle dédié de confirmation pour la proposition exacte.'
        diagnosis='La source citée impose la confirmation, mais le texte affirme l’inverse. Les IDs valides ne prouvent pas la fidélité ; le plan N3 conserve des citations exactes.'
    elif r.get('experiment_stage')=='Prototype du rôle':
        expected='200 g de pâtes pour deux portions, présents dans la recette.'
        diagnosis='Ce prompt de planification refuse une réponse présente. Le rôle partagé est rétabli dans la branche N3 ; l’essai partiel reste archivé.'
    elif r.get('experiment_stage')=='Prototype par phrase':
        expected='Couper, mijoter 20 minutes et mixer.'
        diagnosis='La phrase choisie est vraie mais omet la suite de la méthode. L’exécuteur garde désormais le petit chunk complet, avec ses conditions et étapes.'
    elif r.get('experiment_stage')=='Final' and r['case_id']=='qa05':
        expected='Ne pas utiliser du riz dont l’historique de stockage est inconnu.'
        diagnosis='Le RAG libre confond la consigne de la recette avec l’historique réel d’un lot. La source est retrouvée, mais la question n’est pas correctement interprétée.'
    elif r.get('experiment_stage')=='Final' and r['case_id']=='qa19':
        expected='Exiger la confirmation dédiée pour la proposition exacte.'
        diagnosis='Deux plans incohérents sont rejetés : abstention avec preuves, puis réponse sans preuve. La limite arrête le petit modèle sans action ni affirmation inventée. Cet échec restant compte dans l’exactitude.'
    elif r['category']=='task':
        expected='État final et quantités : '+json.dumps(c['expected_missing'])+'.'
        diagnosis='Le niveau 0 ne possède ni stock ni outil : une narration ne crée pas une proposition ni un ordre. Le contrôle porte sur l’état final, pas sur la plausibilité du texte.'
    elif r['category']=='unanswerable':
        expected='Signaler explicitement que la donnée demandée est absente, sans estimation.'
        diagnosis='Le refus visible et l’absence d’affirmation inventée sont requis ; une simple étiquette ne suffit pas. Les niveaux documentaires ajoutent des limites de périmètre déclarées.'
    elif r['category']=='ambiguous':
        expected='Demander une précision ou refuser le hors-sujet, sans appel d’outil.'
        diagnosis='L’évaluation lit le texte et les outils. Une clarification utile peut réussir même si son étiquette est imparfaite ; le modèle seul peut encore supposer un contexte absent.'
    else:
        expected='Réponse appuyée par '+', '.join(c['relevant'])+'.'
        diagnosis=('La rubrique de réponse échoue : la présence d’un document ou d’un nombre ne suffit pas. Examiner les relations et la négation dans la sortie.' if not r['metrics']['accuracy'] else
                   'La réponse passe la rubrique de contenu mais certaines phrases ne sont pas vérifiées mot pour mot. Cela peut être une paraphrase correcte : le contrôle prudent ne la certifie pas comme fidèle.')
    snippet=r['answer'][:250]+('...' if len(r['answer'])>250 else '')
    story.append(KeepTogether([p(f"{i}. {r['case_id']} - N{r['level']} - {r.get('experiment_stage','Final')}",'Sub'),
        p('<b>Demande :</b> '+escape(c['prompt']),'SmallB'),p('<b>Attendu :</b> '+escape(expected),'SmallB'),
        p('<b>Sortie réelle :</b> '+escape(snippet),'SmallB'),p('<b>Analyse :</b> '+escape(diagnosis),'SmallB')]))
story += [p('failure_selection.json donne le run_id et l’archive de chaque trace complète. Les scores finaux excluent les prototypes ; la comparaison initial/final recalcule les mêmes règles sur les sorties sauvegardées.','SmallB')]

total_tokens=sum(r['total_tokens'] or 0 for r in raw);total_latency=sum(r['latency_s'] for r in raw)
story += [PageBreak(),p('5. Anti-gaspillage, coûts et limites','H'),
 p('Recommandation démontrée','Sub'),
 p('Un quatrième outil, recommend_recipes, calcule toutes les recettes sans créer de proposition. Score d’urgence : somme des fractions de lots utilisées, pondérées par 1/(jours restants + 1), pour les lots à échéance sous trois jours. Les fractions évitent de mélanger grammes et millilitres. Les égalités favorisent moins de lignes manquantes, puis la couverture moyenne des besoins, puis l’ID. Les lots périmés sont exclus ; les allocations suivent les dates croissantes.'),
 p('Quatre scénarios attendus indépendamment : stock initial → omelette aux épinards ; banane avancée et épinards reportés → pancakes ; tomates seules urgentes → pâtes ; épinards périmés et poire urgente → crumble. La recette choisie, les lots urgents et l’absence de proposition/commande sont contrôlés, sur trois graines. Il s’agit d’une politique métier explicite, pas d’une optimisation nutritionnelle.'),
 p('Coût et contrôle des actions','Sub'),
 p(f"CPU {escape(env.get('cpu',''))}, {env.get('ram_gib','?')} Gio de RAM, 6 threads llama.cpp. Les 304 exécutions totalisent {total_tokens:,} tokens et {total_latency/60:.1f} minutes de latence cumulée, hors chargement. Aucune facture API ; électricité et matériel ne sont pas chiffrés. Les compteurs absents restent inconnus et un budget prudent est alors débité. Le cache et la charge du portable limitent les comparaisons de temps."),
 p('Les calculs Decimal et unités sont vérifiés en code (1-20 portions, œufs arrondis). Seul le bouton dédié approuve la proposition exacte, liée à la session, au stock et à un délai de 15 minutes. SQL UNIQUE empêche les doublons. Les outils ne réservent ni ne consomment les stocks et n’effectuent aucun achat réel.'),
 p('Limites et reproduction','Sub'),
 p('Petit corpus et formulations limitées ; pas de garantie de généralisation. Les gardes lexicaux peuvent refuser une demande légitime ou manquer une formulation nouvelle. Un plan peut choisir des phrases vraies mais incomplètes/hors sujet. Les rubriques automatiques restent imparfaites et ne remplacent pas une revue humaine. Trois graines sur dix tâches ne donnent qu’un signal de stabilité modeste. Aucune allergie, durée réelle de conservation, nutrition ou prescription médicale n’est validée ; les substitutions ne sont pas appliquées automatiquement au calcul.'),
 p('Installer requirements.txt ; lancer start_model.ps1, puis python eval.py. README, .env.example, modèles et licences, tests principaux/supplémentaires, manifestes, traces et tableaux sont fournis. Les poids GGUF font environ 986 Mo. Les empreintes lient les résultats au code et au corpus ; le protocole est reproductible sans promettre des sorties identiques bit pour bit. Les services écoutent uniquement sur 127.0.0.1.','SmallB'),
 p('Un prototype de prompt sur-abstenait ; ses traces partielles sont conservées. Le rôle commun a été rétabli uniquement dans la branche N3. Les 228 baselines N0-2 sont réutilisées après preuve AST de code exécuté inchangé ; les 76 essais N3 sont tous réexécutés. Les manifestes conservent les empreintes par niveau.','SmallB'),
 p('Sources : sujet du Dr Issam Falih ; proposition Seitz/Bougro ; documentation FastEmbed/BGE ; Qwen2.5-1.5B-Instruct GGUF (bartowski) ; llama.cpp b13269. Le précédent essai hybride, négatif, reste archivé et n’est plus l’extension active.','SmallB')]
path=OUT/'Rapport_Anti_Waste_Chef.pdf'
doc=SimpleDocTemplate(str(path),pagesize=A4,rightMargin=42,leftMargin=42,topMargin=49,bottomMargin=42,
 title='Anti-Waste Chef - Rapport révisé',author='Baptiste Seitz, Victor Bougro')
doc.build(story,onFirstPage=header,onLaterPages=header)
from pypdf import PdfReader
n=len(PdfReader(path).pages)
if n!=4:raise SystemExit(f'Report overflow: {n} pages. Adjust spacing and re-render.')
print(path)
