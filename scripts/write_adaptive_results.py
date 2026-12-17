"""Publish measured v1.2 outcomes without rewriting v1.1 historical analyses."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
read=lambda n:json.loads((ROOT/n).read_text())
core=read('results/reference/summary.json');challenge=read('results/adaptive_challenge/summary.json');cal=read('results/semantic/calibration.json');audit=read('results/semantic/reference_audit.json')
rate=lambda x:'-' if x is None else f'{100*x:.0f} %'
lines=['# Résultats mesurés v1.2','',
 'Le tableau principal conserve 228 baselines historiques v1.1 (N0-2) et 76 nouvelles sorties N3. Les temps de générations différentes sont descriptifs. La comparaison fraîche et contrôlée des capacités se trouve dans le challenge ci-dessous.','',
 '| Niveau | Exactitude | Abstention | Tâches | pass³ | Tokens | Latence s |','|---|---:|---:|---:|---:|---:|---:|']
for s in core:lines.append(f"| {s['level']} | {rate(s['accuracy'])} | {rate(s['abstention'])} | {rate(s['task_success'])} | {rate(s['pass3'])} | {s['tokens_per_request']:.0f} | {s['latency_s']:.1f} |")
lines+=['','## Challenge frais N2/N3','',
 'Six scénarios × trois graines × deux niveaux, mêmes capacités, validateurs et stock. Deux scénarios injectent un incident transitoire identique. Ces fautes sont contrôlées et déclarées ; les six scénarios n’évaluent que deux recettes.','',
 '| Niveau | Succès | Succès avec incident | Appels LLM | Tokens | Latence s | Essais avec lectures parallèles | Réparations |','|---|---:|---:|---:|---:|---:|---:|---:|']
for s in challenge:lines.append(f"| {s['level']} | {round(s['success']*s['n'])}/{s['n']} | {rate(s['fault_success'])} | {s['llm_calls']:.1f} | {s['tokens']:.0f} | {s['latency_s']:.1f} | {s['parallel_runs']}/{s['n']} | {s['replans']} |")
lines += ['', 'Tous les échecs restent dans les taux. Plusieurs attentes très longues affectent les temps muraux : les latences ne permettent pas une conclusion fiable sur la vitesse. Les appels et tokens sont les indicateurs comparatifs privilégiés. La sécurité est contrôlée par l’état SQL et l’absence d’approbation avant un événement utilisateur.', '',
 '## Audit sémantique indépendant', '',
 'Classifieur NLI séparé du générateur, sans action dans l’application. Références préparées avec IA, champs humains vides : aucune validation humaine revendiquée.', '',
 '| Split | Trois classes | Appuyé/autre | Précision appuyé | Rappel appuyé |','|---|---:|---:|---:|---:|']
for split in ('calibration','validation'):
    s=cal[split];lines.append(f"| {split} (20) | {rate(s['three_class_accuracy'])} | {rate(s['binary_support_accuracy'])} | {rate(s['support_precision'])} | {rate(s['support_recall'])} |")
lines += ['', '| Niveau | Affirmations | Fraction classée appuyée | Réponses toutes appuyées |','|---|---:|---:|---:|']
for s in audit['summary']:lines.append(f"| {s['level']} | {s['n_claims']} | {rate(s['supported_fraction'])} | {rate(s['all_supported_answers'])} |")
lines += ['', 'Les dénominateurs et la segmentation diffèrent du contrôle des passages exacts. Ces taux exploratoires ne sont pas la vérité terrain. Le classifieur conserve des erreurs sur les nombres, conditions et paraphrases ; voir les prédictions et matrices de confusion complètes.', '',
 'Les manifestes lient les sources, corpus, modèles et sorties. Les prototypes ne sont pas inclus dans les résultats finaux. La vidéo v1.1 est historique ; le montage avec voix des auteurs reste à réaliser selon DEMO_V1_2_VOIX.md.']
(ROOT/'docs/RESULTATS_V1_2.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
core_rows=[json.loads(line) for line in (ROOT/'results/adaptive_core/raw.jsonl').read_text(encoding='utf-8').splitlines()]
repairs=[r for r in core_rows if r['status']=='ok' and r.get('workflow',{}).get('replans',0)>0]
if repairs:
    trace=repairs[0]
    (ROOT/'results/replanning_example.json').write_text(json.dumps({'source':'results/adaptive_core/raw.jsonl',
      'controlled_fault':False,'note':'Observed model-plan failure followed by bounded repair. Any confirmation event is the declared scripted USER event of the benchmark, not an actual UI click.',
      'run_id':trace['run_id'],'trace':trace},indent=2),encoding='utf-8')
print('Written docs/RESULTATS_V1_2.md')
