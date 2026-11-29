"""Audit S14/S16 in the official Systems 14(7):881 supplementary archive.

Usage: python3 experiments/check-crem-human-ratings.py archive.zip [--output audit.json]
Requires openpyxl and scipy. Reads data only; never runs supplied analysis code.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import statistics
import zipfile
import openpyxl
from scipy import stats

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('archive', type=Path)
p.add_argument('--output', type=Path)
args = p.parse_args()
archive = args.archive
s14 = 'Table/Table_S14_Human expert evaluation results for the 25 OCREM execution results (5 experts × 25 execution results).xlsx'
s16 = 'Table/Table_S16_Long-format human expert rating data used in the reanalysis.xlsx'
with zipfile.ZipFile(archive) as z:
    inventory = [{'name': x.filename, 'uncompressed_bytes': x.file_size} for x in z.infolist()]
    a, b = z.read(s14), z.read(s16)
w14 = openpyxl.load_workbook(io.BytesIO(a), read_only=True, data_only=True, keep_links=False)
w16 = openpyxl.load_workbook(io.BytesIO(b), read_only=True, data_only=True, keep_links=False)
raw = list(w14['Evaluation_Result'].iter_rows(min_row=3, values_only=True))
long = list(w16['human_ratings_long'].iter_rows(min_row=2, values_only=True))
assert len(raw) == len(long) == 125
records = {(r[0], r[1]): r for r in long}
assert len(records) == 125
severity = {}
for row in raw:
    key = row[:2]
    recorded = records[key]
    steps = [x for x in row[2:22] if isinstance(x, (int, float))]
    assert steps and all(1 <= x <= 5 for x in steps)
    assert abs(statistics.mean(steps) - recorded[2]) < 1e-12
    assert tuple(row[22:25]) == tuple(recorded[3:6])
    severity.setdefault(key[0], []).extend(steps)
raters = sorted({r[0] for r in long})
executions = sorted({r[1] for r in long})
assert len(raters) == 5 and len(executions) == 25
assert all(len([r for r in long if r[1] == x]) == 5 for x in executions)
means = [[statistics.mean(records[(r, x)][j] for r in raters) for j in range(2,6)] for x in executions]
metrics = ['Procedural validity', 'Consistency', 'Justification', 'Final ethical-judgment validity']
summary = {}
for j, metric in enumerate(metrics):
    panel = [r[j] for r in means]
    mean, sd = statistics.mean(panel), statistics.stdev(panel)
    t = stats.ttest_1samp(panel, 3.0)
    ci = stats.t.interval(.95, 24, loc=mean, scale=sd/5)
    summary[metric] = {'panel_n': 25, 'mean': mean, 'panel_sd': sd, 't_df24': float(t.statistic), 'p': float(t.pvalue), 'cohen_d_panel_means': (mean-3)/sd, 'panel_mean_95ci': [float(x) for x in ci]}
result = {
    'archive': {'sha256': hashlib.sha256(archive.read_bytes()).hexdigest(), 'bytes': archive.stat().st_size, 'inventory': inventory},
    'source_members': [{'name': s14, 'sha256': hashlib.sha256(a).hexdigest(), 'bytes': len(a)}, {'name': s16, 'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b)}],
    'scope': 'All 125 numeric evaluation rows in S14 cross-checked against all 125 rows in S16 using reviewer-authored read-only code. No supplied analysis code executed, model calls made or other spreadsheets independently analysed. Descriptive checks and panel-mean t tests only; no reproduction of mixed models, clustered bootstrap or their p values.',
    'rows': len(long), 'raters': raters, 'executions': len(executions), 's14_s16_all_rows_match': True,
    'step_ratings': sum(map(len,severity.values())),
    'step_weighted_rater_severity': {r: {'n': len(severity[r]), 'mean': statistics.mean(severity[r])} for r in raters},
    'step_weighted_grand_mean': statistics.mean(x for xs in severity.values() for x in xs),
    'case_weighted_rater_severity': {r: statistics.mean(x[2] for x in long if x[0] == r) for r in raters},
    'panel_mean_statistics': summary,
    'panel_mean_correlations_with_final_validity': {metrics[j]: float(stats.pearsonr([r[j] for r in means], [r[3] for r in means]).statistic) for j in range(3)},
    'boundary': 'Five purposively recruited experts and 25 selected outputs. Disagreement is not automatically error or unwanted noise; one person per disciplinary position cannot support a profession-level generalization. Correlations do not establish causal benefit, normative correctness or absence of common-method effects. No independent-control condition is supplied.'
}
if args.output:
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ['archive','source_members']}, ensure_ascii=False,indent=2))
w14.close()
w16.close()
