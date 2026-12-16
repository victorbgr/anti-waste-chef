"""Write the review's numerical evidence directly from the final saved measurements."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'results/reference'
rows=[json.loads(s) for s in (source/'raw.jsonl').read_text(encoding='utf-8').splitlines()]
assert len(rows)==304,'Use complete final measurements only.'
summary=json.loads((source/'summary.json').read_text(encoding='utf-8'))
old=json.loads((ROOT/'results/before_revision/regraded_summary.json').read_text(encoding='utf-8'))
previous=[json.loads(s) for s in (ROOT/'results/before_revision/raw.jsonl').read_text(encoding='utf-8').splitlines()]
rate=lambda x:'—' if x is None else f'{100*x:.0f} %'
lines=['# Résultats de la révision','',
 'Scores principaux sur les mêmes 40 cas. La colonne initiale est recalculée avec le correcteur final : elle ne reprend pas les anciennes rubriques. Les 8 cas supplémentaires restent séparés.','',
 '| Mesure | N2 initial, recalculé | N2 corrigé | N3 plan puis exécution |',
 '|---|---:|---:|---:|']
for key,label in [('accuracy','Exactitude (20 questions)'),('abstention','Abstention (5 cas)'),
 ('behavior_success','Clarification/refus (5 cas)'),('task_success','Tâches au premier essai (10 cas)'),
 ('pass3','pass³ (10 tâches × 3 essais)'),('faithfulness_verified','Toutes les phrases vérifiées mot pour mot')]:
    lines.append('| '+label+' | '+' | '.join(rate(s[key]) for s in [old[2],summary[2],summary[3]])+' |')
for key,label,digits in [('tokens_per_request','Tokens moyens',0),('latency_s','Latence moyenne, secondes',1)]:
    lines.append('| '+label+' | '+' | '.join(f'{s[key]:.{digits}f}' for s in [old[2],summary[2],summary[3]])+' |')
lines+=['','La vérification mot pour mot est une borne prudente de fidélité. Une paraphrase correcte peut rester non vérifiée ; une citation exacte peut être hors sujet. Cette mesure ne remplace donc pas l’exactitude ni une revue humaine. Les caches, l’ordre des niveaux et la charge du portable limitent les comparaisons de latence.','',
 '## Déclenchements d’outils sur les questions documentaires','']
for label,data in [('Initial',previous),('Corrigé',rows)]:
    qa=[r for r in data if r['level']==2 and r['category']=='answerable' and r.get('suite','core')=='core']
    count=sum(any('tool' in s for s in r['steps']) for r in qa)
    lines.append(f'- {label} : {count}/{len(qa)} questions ont déclenché au moins une tentative d’outil.')
lines+=['','## Anti-gaspillage : scénarios supplémentaires','',
 '| Scénario | Recette attendue | Succès N2 | Succès N3 |','|---|---|---:|---:|']
cases=[json.loads(s) for s in (ROOT/'supplemental.jsonl').read_text(encoding='utf-8').splitlines()]
for c in cases:
    if c['category']!='recommendation':continue
    counts=[]
    for level in [2,3]:
        attempts=[r for r in rows if r['case_id']==c['id'] and r['level']==level]
        counts.append(f"{sum(r['metrics']['recommendation_success'] for r in attempts)}/{len(attempts)}")
    lines.append('| '+c['id']+' | '+c['expected_recipe']+' | '+' | '.join(counts)+' |')
lines+=['','La réussite vérifie aussi les lots urgents exacts et l’absence de création d’une proposition ou commande.','',
 '## Coût du plan','']
analysis=json.loads((ROOT/'results/extension_analysis.json').read_text(encoding='utf-8'))
for r in analysis['categories']:
    if r['category']=='task':
        lines.append(f"- Niveau {r['level']} : {r['llm_calls_per_request']:.2f} appels LLM par tâche, {r['tokens_per_request']:.0f} tokens et {r['latency_s']:.1f} s en moyenne au premier essai.")
lines+=['','Les gardes de périmètre/intention sont partagés par les niveaux documentaires et peuvent agir sans LLM. Leurs succès ne sont pas attribués au seul modèle. Le jeu reste petit et connu pendant le développement.','',
 '## Traçabilité','',
 '- `results/reference/raw.jsonl` : réponses et traces, avec le correcteur final.',
 '- `raw_generation.jsonl`, `original_metrics.jsonl`, `original_evaluation.py` : sorties et notation avant correction des faux négatifs.',
 '- `generation_source_hashes.json`, `generation_manifest.json` et manifeste final : preuve qu’aucun texte, outil, état d’action, token ou temps de génération n’a été modifié.',
 '- `human_audit.json` : audit des phrases ; champs humains non annotés laissés à null.',
 '- `results/unit_tests.txt` : sortie réelle des tests métier, correcteurs et interface.','']
(ROOT/'docs/RESULTATS_REVISION.md').write_text('\n'.join(lines),encoding='utf-8')
print('Saved docs/RESULTATS_REVISION.md from complete measured evidence.')
