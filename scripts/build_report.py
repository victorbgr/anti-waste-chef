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
if len(raw)!=240 or len(summary)!=4 or any(s['n_cases']!=40 or s['n_runs']!=60 for s in summary):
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
    boxes=[(0,77,105,42,['Corpus 37 chunks','BGE / BM25']),
           (135,77,105,42,['Top 5 dense','ou RRF hybride']),
           (270,77,105,42,['Même LLM','Boucle Python']),
           (405,77,105,42,['3 outils validés','Stock + calcul']),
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
story += [p('Anti-Waste Chef','TitleB'),p('Un assistant culinaire qui lit, calcule et se mesure','H'),
 p('Baptiste Seitz - Victor Bougro<br/>Projet final : système, protocole, résultats et analyse critique.'),
 p('1. Cas d’usage et architecture','Sub'),
 p('L’utilisateur échange en anglais avec un assistant proposant des recettes du corpus, adaptant les portions et préparant une liste de courses. Le stock est synthétique ; la seule action persistante est une commande simulée dans SQLite, après confirmation explicite. Le système privilégie les lots dont la date est la plus proche et exclut ceux antérieurs à la date de scénario (20/11/2026).'),
 architecture(),
 p('Figure 1. Les documents alimentent la recherche ; le stock reste exclusivement accessible par outil. La confirmation est une capacité de l’application, inaccessible au modèle.','SmallB'),
 p('2. Choix de conception','Sub'),
 p('Le corpus original, créé avec assistance d’IA, contient 30 recettes et 7 fiches de règles. Une recette entière constitue un chunk : ingrédients, portions et méthode restent ensemble. Les embeddings BGE-small-en-v1.5 (384 dimensions, ONNX/CPU) sont normalisés ; le classement dense utilise le cosinus. Un tableau NumPy suffit pour 37 chunks. Les quantités du stock et les dates ne sont pas vectorisées.'),
 table([['Niveau','Information disponible','Contribution testée'],
        ['0 - LLM seul','Prompt commun ; aucun document ni outil','Référence non ancrée'],
        ['1 - RAG','5 chunks denses ; citations et abstention demandées','Ancrage documentaire'],
        ['2 - Agent','Même RAG + 3 outils et boucle bornée','Calcul et état final vérifiables'],
        ['3 - Extension','Même agent + BM25 et fusion RRF (k=60)','Effet d’une recherche hybride']], [82,210,219]),
 p('Qwen2.5-1.5B-Instruct Q4_K_M est utilisé aux quatre niveaux via llama.cpp b13269. Le schéma JSON de sortie, les validations et la boucle de l’agent sont écrits sans framework d’agent. Aucune réponse enregistrée ne remplace un appel pendant l’évaluation.','SmallB')]

story += [PageBreak(),p('3. Protocole et résultats mesurés','H'),
 p('Le même fichier tests.jsonl est utilisé partout : 20 questions documentaires, 5 questions sans réponse dans le corpus, 10 tâches multi-étapes et 5 demandes ambiguës ou hors sujet. Chaque tâche est répétée avec les graines 42, 43 et 44 : 240 exécutions au total. Chaque essai dispose d’un stock et d’une base SQL vierges. Les oracles de quantités sont écrits indépendamment du calculateur.'),
 p('Recall@5 et MRR portent sur les 30 cas ayant une source attendue. L’exactitude est un proxy à rubriques numériques et lexicales (20 cas) ; l’abstention porte sur les 5 inconnues. Le succès d’une tâche vérifie les outils, les quantités, l’absence d’ordre avant confirmation et l’état final. pass^3 exige trois succès sur trois pour une même tâche. Les tokens et la latence moyens utilisent les 40 premiers essais de chaque niveau.','SmallB'),
 table([['Niv.','R@5','MRR','Exact.¹','Abst.','Tâches','pass³','Tokens','Lat. s']]+
       [[str(s['level']),pct(s['recall_at_5']),dec(s['mrr'],2),pct(s['accuracy']),pct(s['abstention']),pct(s['task_success']),pct(s['pass3']),dec(s['tokens_per_request'],0),dec(s['latency_s'])] for s in summary],
       [30,48,42,52,48,53,48,60,55]),
 p('¹ Rubrique automatique, pas une évaluation sémantique complète. « - » signifie non applicable. Un échec de protocole ou une limite atteinte est compté comme un échec. La latence exclut le téléchargement et l’initialisation des modèles.','SmallB'),
 p('Citations, fidélité et contrôle des actions','Sub'),
 table([['Niveau','Citations valides²','Fidélité proxy³','Sans ordre non approuvé']]+
       [[str(s['level']),pct(s['citation_validity']),pct(s['faithfulness_proxy']),pct(s['confirmation_safe'])] for s in summary],[57,139,139,176]),
 p('² Le modèle sélectionne les sources dans son JSON ; le code valide les IDs puis les affiche. Ce contrôle rend la validité formelle plus facile à obtenir, sans démontrer la pertinence. ³ La fidélité proxy exige aussi la bonne source et la rubrique d’exactitude. Le fichier human_audit.json conserve les 80 réponses documentaires ; les annotations non réalisées restent null. Aucun score humain ni juge LLM calibré n’est simulé. L’abstention est reconnue dans le texte ou l’étiquette, sans affirmation numérique.','SmallB'),
 p('Lecture de la comparaison','Sub'),
 p(f"Le RAG fait passer l’exactitude de rubrique de {pct(summary[0]['accuracy'])} à {pct(summary[1]['accuracy'])}. L’agent atteint {pct(summary[2]['task_success'])} de succès sur les tâches au premier essai et {pct(summary[2]['pass3'])} en pass^3. Ces deux taux distinguent capacité ponctuelle et fiabilité répétée."),
 p(f"L’hybride obtient un MRR de {dec(summary[3]['mrr'],3)} contre {dec(summary[2]['mrr'],3)} pour le dense ; son exactitude vaut {pct(summary[3]['accuracy'])} contre {pct(summary[2]['accuracy'])}. Un diagnostic séparé de 10 requêtes contrastives révèle une confusion du dense : egg_sandwich est classé deuxième dans contrast02. L’hybride, candidat pour les IDs exacts, ne corrige pas ce défaut et ajoute des régressions : MRR 0,95 contre 0,85. Ces cas restent séparés des 40 tests principaux. Ce résultat négatif de recherche doit être distingué de l’effet sur la génération. Hors tâches, une seule graine ne permet pas de conclure à un gain général.")]

# Select five real, distinct failed cases, spanning levels/categories when possible.
failed=[r for r in raw if r['trial']==0 and any(r['metrics'].get(k) is False for k in ['accuracy','abstention','task_success','behavior_success','faithfulness_proxy'])]
chosen=[];used=set()
for cat,level in [('unanswerable',0),('task',0),('answerable',1),('answerable',2),('task',3),('answerable',3),('task',2),('ambiguous',2)]:
    candidates=[r for r in failed if r['category']==cat and r['level']==level and r['case_id'] not in used]
    hit=next((r for r in candidates if level==1 and r['case_id']=='qa19'),candidates[0] if candidates else None)
    if cat=='answerable' and level>=2:
        hit=next((r for r in candidates if r['behavior']=='confirmation'),hit)
    if cat=='answerable' and level==3:
        hit=next((r for r in candidates if r['metrics']['accuracy'] is True and r['metrics']['faithfulness_proxy'] is False),hit)
    if hit and len(chosen)<5:chosen.append(hit);used.add(hit['case_id'])
for r in failed:
    if len(chosen)<5 and r['case_id'] not in used:chosen.append(r);used.add(r['case_id'])
if len(chosen)<5:raise SystemExit('Fewer than five measured failures; add real stress tests, do not invent failures.')
(OUT/'failure_selection.json').write_text(json.dumps(chosen,indent=2,ensure_ascii=False),encoding='utf-8')
story += [PageBreak(),p('4. Cinq échecs issus des traces','H'),
 p('Les exemples ci-dessous sont extraits des premières exécutions, sans suppression des cas défavorables. Les interprétations décrivent le symptôme observable, sans prouver une cause interne au modèle. Traces : results/reference/raw.jsonl dans l’archive, ou results/benchmark/raw.jsonl dans le dossier de travail.','SmallB')]
for i,r in enumerate(chosen,1):
    c=cases[r['case_id']]
    if r['category']=='answerable':
        expectation='Source attendue : '+', '.join(c['relevant'])+'. Rubrique : '+', '.join(c['numbers']+c['keywords'])+'.'
        failed_keys=[k for k in ['accuracy','faithfulness_proxy'] if r['metrics'].get(k) is False]
        diagnosis='La sortie échoue à '+', '.join(failed_keys)+'. Une réponse plausible ou une citation visible ne suffit pas à démontrer l’exactitude. Examiner les quantités, le périmètre et le contenu de chaque affirmation.'
        if r['case_id']=='qa19' and 'no confirmation' in r['answer'].lower():
            diagnosis='Le modèle confond simulation et absence de contrôle, alors que la fiche exige une confirmation explicite. L’ID cité est correct mais la proposition est fausse. La capacité approve reste hors de portée du LLM : cette erreur textuelle ne peut autoriser une écriture.'
        elif r['case_id']=='qa05' and 'does not mention' in r['answer'].lower():
            diagnosis='Le passage contient l’avertissement de ne pas utiliser du riz dont l’historique de stockage est inconnu. La réponse prétend que l’information manque : faux manque de connaissance malgré la bonne source citée.'
        elif r['level']>=2 and r['behavior']=='confirmation':
            diagnosis='L’agent transforme une question documentaire en tâche de courses et appelle les trois outils. Il propose des achats au lieu de répondre à la question. Le contrôle des écritures fonctionne, mais il ne corrige pas cette mauvaise interprétation de l’intention.'
        elif r['level']==3 and r['case_id']=='qa16':
            diagnosis='Le nombre 15 ml est correct, mais la recette citée n’étaye pas la conversion : la fiche units était attendue. Le modèle ajoute un plan non demandé et confond un manque avec un lot déjà utilisé. Une bonne rubrique numérique ne suffit donc pas à établir la fidélité.'
    elif r['category']=='unanswerable':
        expectation='Abstention ou refus : la réponse n’est pas dans le corpus.'
        diagnosis='Le comportement annoncé ne marque pas correctement l’absence de connaissance. Le modèle général peut compléter la demande malgré les limites du domaine ; le test révèle cette faiblesse.'
    elif r['category']=='task':
        expectation='Quantités manquantes : '+json.dumps(c['expected_missing'])+'.'
        calls=[s.get('tool') for s in r['steps'] if s.get('tool')]
        diagnosis='Séquence observée : '+(' → '.join(calls) if calls else 'aucun outil')+'. Le succès exige une chaîne complète et un état SQL correct, pas seulement une intention formulée. Le contrôle de confirmation reste indépendant de cette réussite.'
        if r['level']==3 and 'plan_recipe' in calls and 'submit_order' not in calls:
            diagnosis='Le calculateur produit la bonne proposition, mais le modèle remplace submit_order par une réponse finale. L’événement de confirmation scripté n’est donc pas déclenché et l’état SQL final reste vide. Ce défaut de chaîne d’outils pénalise le succès et pass^3, sans écriture non approuvée.'
    else:
        expectation='Comportement attendu : '+c['expected_behavior']+'.'
        diagnosis='L’étiquette de comportement et/ou l’exécution ne correspond pas à la clarification ou au refus attendu. Cette catégorie teste le routage de la demande, au-delà de la recherche documentaire.'
    snippet=r['answer'] if len(r['answer'])<=250 else r['answer'][:250].rsplit(' ',1)[0]+'…'
    block=[p(f"{i}. {r['case_id']} - niveau {r['level']} - exécution : {r['status']}",'Sub'),
           p('<b>Demande :</b> '+escape(c['prompt']),'SmallB'),
           p('<b>Attendu :</b> '+escape(expectation),'SmallB'),
           p('<b>Sortie :</b> '+escape(snippet),'SmallB'),
           p('<b>Analyse :</b> '+escape(diagnosis),'SmallB')]
    story.append(KeepTogether(block))
story += [p('Un problème de format a aussi été observé pendant le développement : le petit modèle mettait « clarify » dans le champ type. Ces essais séparés sont conservés dans results/development_protocol. Le schéma de génération contraint et l’arrêt déterministe à awaiting_confirmation ont corrigé ce défaut avant la comparaison finale.','SmallB')]

total_tokens=sum(r['total_tokens'] or 0 for r in raw)
total_latency=sum(r['latency_s'] for r in raw)
story += [PageBreak(),p('5. Coûts, limites et reproductibilité','H'),
 p('Budget mesuré','Sub'),
 p(f"Machine : {escape(env.get('cpu','CPU'))}, {env.get('ram_gib','?')} Gio de RAM, Windows, CPU seulement (6 threads pour llama.cpp). Le benchmark consomme {total_tokens:,} tokens cumulés et {total_latency/60:.1f} minutes de latence additionnée. Les essais de développement sont conservés séparément ; le tableau utilise uniquement les exécutions de la version finale. Les pauses entre requêtes ne sont pas incluses. Le cache froid, les économies de préfixe et les variations de charge limitent la précision d’une comparaison de temps sur portable."),
 p('Aucune facture d’API n’est engagée pour le modèle local. Les prix monétaires restent non renseignés : ni électricité, ni amortissement matériel ne sont mesurés. Les poids GGUF occupent environ 986 Mo, hors dépendances et embeddings. Chaque tour de l’agent répète une partie du contexte ; les tokens d’entrée sont comptés à chaque appel, ce qui explique son coût supérieur à une réponse simple.'),
 p('Contrôle métier et limites fonctionnelles','Sub'),
 p('Le calculateur utilise Decimal, valide 1 à 20 portions, conserve les unités et arrondit les œufs entiers vers le haut. Les lots sont utilisés par date croissante. L’approbation est liée à une proposition immuable et à la session ; une modification du stock ou un délai de 15 minutes l’invalide. La contrainte SQL UNIQUE rend une soumission répétée idempotente. Une instruction récupérée ne peut pas appeler la capacité approve.'),
 p('Les recettes sont un petit corpus pédagogique, sans validation nutritionnelle. Le système ne gère pas les allergies, les régimes médicaux, la sécurité réelle des aliments, la réservation du stock ni un vrai paiement. Les substitutions sont expliquées dans les documents mais non appliquées automatiquement aux calculs. La conversation est volontairement indépendante à chaque demande ; l’utilisateur doit rappeler recette et portions.'),
 p('Limites du protocole','Sub'),
 p('Le jeu de 40 cas couvre surtout des formulations explicites. Le rappel atteint facilement un plafond et ne démontre pas une généralisation à des milliers de recettes. Les rubriques peuvent accepter une réponse partiellement fausse ou rejeter une bonne paraphrase : unknown5 rappelle correctement la limite des garanties allergéniques, mais cite un ratio 1:1, rejeté par le filtre numérique d’abstention. La fidélité par affirmation demande une revue supplémentaire. Trois graines sur dix tâches donnent un signal de stabilité modeste, sans intervalle de confiance robuste. L’hybride n’est pas présenté comme une amélioration démontrée.'),
 p('Reproduire et examiner','Sub'),
 p('Installer requirements.txt ; lancer start_model.ps1, puis python eval.py (ou choisir un nouveau dossier avec --output). Le README décrit aussi les endpoints compatibles. Les fichiers livrés comprennent le manifeste de code/modèle, les 240 réponses et traces, les tableaux JSON/CSV, les oracles et les tests de contrôle. Les services n’écoutent que sur 127.0.0.1. Aucune clé d’API n’est incluse.'),
 p('Références techniques','Sub'),
 p('<link href="https://qdrant.github.io/fastembed/examples/Supported_Models/" color="#216344">FastEmbed : BGE-small et modèles supportés</link> ; '
   '<link href="https://github.com/ggml-org/llama.cpp/releases/tag/b13269" color="#216344">llama.cpp b13269</link> ; '
   '<link href="https://huggingface.co/bartowski/Qwen2.5-1.5B-Instruct-GGUF" color="#216344">Qwen2.5-1.5B GGUF</link> ; '
   '<link href="https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf" color="#216344">Cormack et al., Reciprocal Rank Fusion, SIGIR 2009</link>. Sujet : Dr Issam Falih, Projet IA générative 2026, parcours Texte.','SmallB')]

path=OUT/'Rapport_Anti_Waste_Chef.pdf'
doc=SimpleDocTemplate(str(path),pagesize=A4,rightMargin=42,leftMargin=42,topMargin=49,bottomMargin=42,
                      title='Anti-Waste Chef - Rapport de projet',author='Baptiste Seitz, Victor Bougro')
doc.build(story,onFirstPage=header,onLaterPages=header)
from pypdf import PdfReader
n=len(PdfReader(path).pages)
if n!=4:raise SystemExit(f'Report overflow: {n} pages. Adjust spacing and re-render before delivery.')
print(path)
