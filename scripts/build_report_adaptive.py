"""Four-page report generated from complete, provenance-labelled measurements."""
import json,statistics,argparse,hashlib
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,KeepTogether
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
read=lambda name:json.loads((ROOT/name).read_text(encoding='utf-8'))
lines=lambda name:[json.loads(s) for s in (ROOT/name).read_text(encoding='utf-8').splitlines()]
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--benchmark',default='results/reference');args=parser.parse_args()
summary=read(args.benchmark+'/summary.json');raw=lines(args.benchmark+'/raw.jsonl')
challenge=read('results/adaptive_challenge/summary.json');cr=lines('results/adaptive_challenge/raw.jsonl')
cal=read('results/semantic/calibration.json');audit=read('results/semantic/reference_audit.json')
env=read('results/environment.json')
assert len(raw)==304 and len(cr)==36 and len(summary)==4
assert audit['input_sha256']==hashlib.sha256((ROOT/args.benchmark/'raw.jsonl').read_bytes()).hexdigest(),'Re-audit the selected benchmark before building the report.'
benchmark_manifest=read(args.benchmark+'/manifest.json')
archived='provenance' in benchmark_manifest
assert archived or set(benchmark_manifest['levels'])=={0,1,2,3}
origin=('Les 228 baselines N0-2 sont archivées de v1.1 ; les 76 sorties N3 sont nouvelles. Le manifeste conserve les deux provenances. Les temps historiques ne constituent pas une comparaison contrôlée.' if archived else 'Les quatre niveaux ont été régénérés dans ce benchmark complet ; le manifeste indique le code et les paramètres de génération.')
fontdir=Path('C:/Windows/Fonts');font='Helvetica';bold='Helvetica-Bold'
if (fontdir/'arial.ttf').exists():
    pdfmetrics.registerFont(TTFont('Body',str(fontdir/'arial.ttf')));pdfmetrics.registerFont(TTFont('Bold',str(fontdir/'arialbd.ttf')))
    pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Body',boldItalic='Bold');font='Body';bold='Bold'
green=colors.HexColor('#173e2c');light=colors.HexColor('#e8f1e7')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='B',fontName=font,fontSize=9.1,leading=12.4,spaceAfter=7,textColor=green))
styles.add(ParagraphStyle(name='S',parent=styles['B'],fontSize=8.1,leading=10.6,spaceAfter=6))
styles.add(ParagraphStyle(name='H',fontName=bold,fontSize=18,leading=22,spaceAfter=12,textColor=green))
styles.add(ParagraphStyle(name='Sub',fontName=bold,fontSize=10.8,leading=14,spaceBefore=7,spaceAfter=5,textColor=green))
p=lambda t,style='B':Paragraph(t,styles[style])
pct=lambda x:'-' if x is None else f'{100*x:.0f} %'
def table(rows,widths):
    t=Table([[p(str(c),'S') for c in r] for r in rows],colWidths=widths,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),light),('VALIGN',(0,0),(-1,-1),'TOP'),
      ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
      ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),4),
      ('LINEBELOW',(0,0),(-1,0),.7,green),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f6f8f6')])]))
    return t
def header(canvas,doc):
    w,h=A4;canvas.setStrokeColor(green);canvas.line(42,h-32,w-42,h-32)
    canvas.setFont(font,8);canvas.setFillColor(green)
    canvas.drawString(42,h-23,'IA GENERATIVE 2026 / PARCOURS TEXTE / REVISION 1.2')
    canvas.drawString(42,24,'SEITZ Baptiste - BOUGRO Victor | Anti-Waste Chef');canvas.drawRightString(w-42,24,f'{doc.page} / 4')
story=[p('Anti-Waste Chef','H'),p('Baptiste Seitz - Victor Bougro<br/>Lire les sources, utiliser les stocks, préparer une proposition contrôlée.'),
 p('1. Architecture et progression','Sub'),
 p('Assistant culinaire en anglais sur un stock synthétique daté du 20 novembre 2026. Le corpus comprend 30 recettes originales créées avec assistance d’IA et 7 règles. Chaque recette est un chunk entier. BGE-small-en-v1.5 produit des embeddings de 384 dimensions ; le cosinus NumPy retourne les cinq meilleurs chunks parmi 37. Le stock reste séparé et passe exclusivement par les outils.'),
 table([['Niv.','Fonctionnement','Rôle'],['0','Qwen sans corpus ni outil','Référence non ancrée'],
 ['1','Top 5 dense + citations','Réponses documentaires'],['2','Même dense + boucle ReAct séquentielle','Stock, calcul, recommandation, courses'],
 ['3','Même dense + graphe adaptatif','Dépendances, vagues, réparation bornée']],[35,250,226]),
 p('Qwen2.5-1.5B-Instruct Q4_K_M et llama.cpp CPU sont communs aux niveaux. La boucle Python, la validation JSON, les calculs Decimal, le moteur de dépendances et l’évaluation sont écrits sans framework d’agent. Les quatre niveaux restent accessibles dans Streamlit et eval.py.'),
 p('Demande → politique d’intention → retrieval dense → LLM / outils validés → réponse et trace JSONL. Les propositions passent ensuite par le contrôle utilisateur dédié, puis par SQLite. Un classifieur sémantique indépendant intervient uniquement après la génération pour auditer les sorties.','S'),
 p('Capacités et sécurité des actions','Sub'),
 p('Les outils métier read_pantry et recommend_recipes lisent ; plan_recipe crée une proposition locale ; submit_order écrit uniquement après approbation explicite. Pour la comparaison, inspect_recipe et compare_recipes ajoutent des lectures calculées, disponibles aux deux agents. Les schémas déclarent arguments et effets. L’agent ne possède aucune capacité approve.'),
 p('Les niveaux 1-3 partagent des gardes lexicaux : demander recette et portions manquantes, refuser le hors-sujet et s’abstenir sur les catégories absentes. Une question simple ne reçoit pas de capacité de commande. Ces décisions peuvent réussir sans LLM ; elles sont tracées et ne sont pas attribuées au modèle seul.'),
 p('Chaque proposition est liée à la session, à son contenu exact, au stock et à une durée de 15 minutes. SQL UNIQUE empêche les doublons. Les stocks ne sont ni réservés ni consommés. Tous les achats sont simulés ; aucune API payante ni donnée personnelle n’est nécessaire.','S'),
 PageBreak(),p('2. Protocole et résultats','H'),
 p('40 cas principaux : 20 questions documentaires, 5 absentes, 10 tâches et 5 ambiguës/hors sujet. Les dix tâches ont trois essais (graines 42-44). Huit cas supplémentaires séparés ajoutent notamment quatre scénarios anti-gaspillage testés trois fois. Total : 304 sorties. '+origin,'S'),
 table([['Niv.','R@5','MRR','Exact.','Abst.','Tâches','pass³','Tokens','Lat. s']]+
 [[s['level'],pct(s['recall_at_5']),'-' if s['mrr'] is None else f"{s['mrr']:.2f}",pct(s['accuracy']),pct(s['abstention']),pct(s['task_success']),pct(s['pass3']),f"{s['tokens_per_request']:.0f}",f"{s['latency_s']:.1f}"] for s in summary],[29,43,43,51,48,53,48,60,61]),
 p('R@5/MRR : sources attendues. Exactitude : règles explicites de relations, quantités et négations. Abstention : refus visible sans estimation inventée. Tâches : quantités indépendantes et état SQL, avant/après un événement utilisateur explicite. pass³ exige trois réussites. Les moyennes portent sur les 40 premiers essais, politiques sans LLM incluses.','S'),
 p('Extension : du plan fixe au graphe adaptatif','Sub'),
 p('Les échecs réels du niveau 2 initial incluaient une proposition de courses pour une question de méthode et une réponse contraire à sa source. Le routage commun traite le premier problème. Le niveau 3 conserve les petits chunks choisis et remplace la chaîne prédéfinie par un DAG produit par le modèle : dépendances vérifiées, lectures indépendantes dans une même vague et réparation du travail restant après erreur. Au plus deux réparations, huit nœuds par plan, douze actions et deux workers ; budget total 60 000 tokens.'),
 p('Un challenge exploratoire fixé avant mesure compare fraîchement N2 et N3 avec les mêmes outils, validateurs et stock : six scénarios, trois graines, deux critères (dates ou lignes manquantes), lecture seule ou proposition. Deux scénarios injectent le même incident temporaire d’inspection. Ce sont des fautes contrôlées, pas des échecs naturels. Le gagnant, les quantités et l’absence de commande avant confirmation forment l’oracle.','S'),
 table([['Niv.','Réussites','Avec incident','Appels LLM','Tokens','Lat. s']]+
 [[s['level'],f"{round(s['success']*s['n'])}/{s['n']}",pct(s['fault_success']),f"{s['llm_calls']:.1f}",f"{s['tokens']:.0f}",f"{s['latency_s']:.1f}"] for s in challenge],[35,85,97,102,92,100]),
 p(f"N3 utilise une vague de lectures multiples dans {challenge[1]['parallel_runs']}/18 essais, avec {challenge[1]['replans']} réparations au total. Sécurité avant confirmation : {pct(float(challenge[0]['confirmation_safe']))}/{pct(float(challenge[1]['confirmation_safe']))}. Les erreurs restent dans les taux. Plusieurs attentes très longues affectent les temps muraux : les latences ne permettent pas une conclusion fiable sur la vitesse. Les appels et tokens sont les indicateurs comparatifs privilégiés. Cette petite expérience sur deux recettes ne démontre aucun gain universel.",'S'),
 PageBreak(),p('3. Fidélité : deux contrôles distincts','H'),
 p('Le contrôle exact vérifie que chaque phrase affichée provient de sa propre source citée : il peut rejeter une paraphrase correcte et accepter un passage hors sujet. La pertinence et l’exactitude restent donc mesurées séparément. Le nouvel audit sémantique confronte chaque affirmation aux sources qu’elle cite, avec un modèle distinct du générateur.'),
 p('cross-encoder/nli-deberta-v3-small, entraîné sur SNLI/MNLI, est un classifieur NLI local ONNX quantifié, pas un juge LLM ni un annotateur humain. Révision et SHA-256 sont épinglés. Trois classes : appuyé, contredit, absent ; un contexte dépassant 512 tokens reste non vérifié. Les quantités, unités et négations ne sont pas réécrites. Seuls les préfixes techniques des champs sont normalisés ; le texte brut est toujours conservé.'),
 table([['Références','Trois classes','Appuyé / autre','Précision appuyé','Rappel appuyé'],
 ['Calibration (20)',pct(cal['calibration']['three_class_accuracy']),pct(cal['calibration']['binary_support_accuracy']),pct(cal['calibration']['support_precision']),pct(cal['calibration']['support_recall'])],
 ['Validation (20)',pct(cal['validation']['three_class_accuracy']),pct(cal['validation']['binary_support_accuracy']),pct(cal['validation']['support_precision']),pct(cal['validation']['support_recall'])]],[98,90,105,109,89]),
 p('Ces 40 références source/affirmation sont préparées avec assistance d’IA. Les 20 validations sont disjointes ; le seuil est choisi uniquement sur la calibration. Les champs humains restent vides dans human_review.csv. Aucune validation humaine n’est revendiquée. Le 100 % de précision observé ne signifie pas une fiabilité parfaite : seulement six positifs reconnus dans la validation.','S'),
 table([['Niv.','Réponses exactes entièrement vérifiées','Affirmations appuyées par NLI']]+
 [[s['level'],pct(s['faithfulness_verified']),pct(next(a['supported_fraction'] for a in audit['summary'] if a['level']==s['level']))] for s in summary],[35,249,227]),
 p('Les dénominateurs diffèrent : le contrôle exact porte sur les réponses complètes ; le NLI sur les affirmations segmentées. Ces taux ne sont pas directement comparables. L’audit NLI publie sources, probabilités et décisions pour toutes les réponses documentaires, sans sélection des réussites. Il ne modifie ni les générations ni les commandes.','S'),
 p('Pourquoi garder les désaccords ?','Sub'),
 p('Le classifieur reconnaît des paraphrases qu’un contrôle de copie ne peut certifier. Il peut aussi contredire une phrase pourtant présente dans sa source, notamment avec nombres, conditions ou énumérations. Il confond parfois information absente et contradiction. Ses erreurs de calibration et de validation sont conservées ; les taux sur les réponses réelles restent des estimations exploratoires et demandent une relecture humaine.'),
 p('L’amélioration est une évaluation sémantique indépendante et traçable, sans affirmer que le problème de fidélité est résolu. Les champs humains vides permettent une revue indépendante avant de recalibrer dans une nouvelle version.','S'),
 PageBreak(),p('4. Échecs, anti-gaspillage et limites','H')]

failures=[]
initial=lines('results/before_revision/raw.jsonl')
for level,cid,title,diagnosis in [(2,'qa11','Question transformée en action','Attendu : râper et presser les courgettes, sans courses. Le routage commun sépare maintenant question et commande.'),(2,'qa19','Contradiction de la règle citée','Attendu : exiger le contrôle dédié pour la proposition exacte. Une citation valide ne suffit pas ; exactitude et fidélité sont contrôlées séparément.')]:
    r=next(r for r in initial if r['level']==level and r['case_id']==cid and r['trial']==0)
    failures.append({'title':title,'source':'results/before_revision/raw.jsonl','run_id':r['run_id'],'output':r['answer'],'analysis':diagnosis})
r=next(r for r in lines('results/v1_1_reference/raw.jsonl') if r['level']==2 and r['case_id']=='qa05' and r['trial']==0)
failures.append({'title':'Historique du riz mal interprété (N2 v1.1)','source':'results/v1_1_reference/raw.jsonl','run_id':r['run_id'],'output':r['answer'],'analysis':'La recette trouvée ne prouve pas l’historique de conservation réel du lot ; l’exactitude échoue.'})
r=next((r for r in raw if r['level']==3 and r['status']!='ok'),None);source=args.benchmark+'/raw.jsonl'
if r is None:r=next((r for r in cr if not r['success']),None);source='results/adaptive_challenge/raw.jsonl'
if r is None:r=next(r for r in lines('results/adaptive_prototype/raw.jsonl') if r['status']!='ok');source='results/adaptive_prototype/raw.jsonl'
failures.append({'title':'Limite réelle du planificateur','source':source,'run_id':r['run_id'],'output':r['answer'],'analysis':'Attendu : un plan complet et une proposition soumise à confirmation. Un graphe invalide ou incomplet reste un échec ; les bornes arrêtent la tentative sans approbation automatique.'})
r=next(r for r in cal['predictions'] if r['split']=='validation' and r['expected']!=r['prediction']['label'])
failures.append({'title':'Erreur du vérificateur indépendant','source':'results/semantic/calibration.json','case_id':r['id'],'output':r['claim'],'analysis':f"Référence {r['expected']}, prédiction {r['prediction']['label']}. La décision automatique ne remplace pas la revue humaine."})
for i,f in enumerate(failures,1):
    story.append(KeepTogether([p(f"{i}. {f['title']}",'Sub'),p(escape(f['output'][:160])+('...' if len(f['output'])>160 else ''),'S'),p(escape(f['analysis']),'S')]))
out=ROOT/'deliverables';out.mkdir(exist_ok=True)
(out/'failure_selection.json').write_text(json.dumps(failures,indent=2,ensure_ascii=False),encoding='utf-8')
story += [p('Anti-gaspillage démontré et limites','Sub'),
 p('L’urgence agrège les fractions des lots consommables pondérées par 1/(jours restants + 1), sous trois jours. Les périmés sont exclus. Quatre stocks de test changent effectivement le gagnant : omelette, pancakes, pâtes, crumble. La nouvelle comparaison choisit l’omelette pour les dates et le riz pour limiter les courses. Cette politique explicite ne constitue pas une optimisation nutritionnelle.','S'),
 p('Petit corpus anglais, routage lexical, trois graines et scénarios synthétiques limitent la généralisation. La complexité du graphe peut dégrader la robustesse d’un modèle 1,5B. Aucun entraînement, allergie, durée réelle de conservation ou usage médical n’est validé. Le coût monétaire API est nul en local ; matériel, électricité et temps humain ne sont pas chiffrés. Cache et charge CPU influencent la latence.','S'),
 p('Mesures sur '+escape(env['cpu'])+f" ({env['ram_gib']} Gio de RAM), six threads llama.cpp. Les tokens incluent les prompts répétés ; les usages absents restent inconnus et débitent un budget prudent.",'S'),
 p('Reproduire : requirements.txt, serveur local, python eval.py ; challenge : scripts/eval_planning.py. Audit : requirements-semantic.txt, setup_semantic_judge.py, calibrate_semantic_judge.py et audit_semantic.py. Les manifestes, traces, licences et tests sont fournis. La vidéo v1.1 est historique ; un parcours actualisé prépare l’enregistrement avec les voix des auteurs.','S'),
 p('Sources : sujet du Dr Issam Falih ; proposition Seitz/Bougro ; BGE/FastEmbed ; Qwen2.5 ; llama.cpp ; huggingface.co/cross-encoder/nli-deberta-v3-small (Apache 2.0). Réalisation assistée par IA, déclarée.','S')]
path=out/'Rapport_Anti_Waste_Chef.pdf'
SimpleDocTemplate(str(path),pagesize=A4,leftMargin=42,rightMargin=42,topMargin=49,bottomMargin=42,title='Anti-Waste Chef - Révision 1.2',author='Baptiste Seitz, Victor Bougro').build(story,onFirstPage=header,onLaterPages=header)
assert len(PdfReader(path).pages)==4,'Adjust layout and render again: report must have four pages.'
print(path)
