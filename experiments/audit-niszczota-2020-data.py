"""Independently audit public OSF workbook aggregates without emitting raw records.

Usage: python3 experiments/audit-niszczota-2020-data.py DATA.xlsx
Reads only IDs for counting, task assignments, task scores and questionnaire items.
No author code, financial forecasts, free text or personal profiling is executed.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


def fit(y, x):
    residual = y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
    return float(residual @ residual), int(np.linalg.matrix_rank(x))


def nested(y, small, full):
    ss0, k0 = fit(y, small)
    ss1, k1 = fit(y, full)
    df1, df2 = k1-k0, len(y)-k1
    f = max(0., (ss0-ss1)/df1/(ss1/df2))
    return {'F': f, 'df': [df1, df2], 'p': float(stats.f.sf(f, df1, df2))}


def contrast(values):
    levels = np.unique(values)
    assert len(levels) == 2
    return np.where(values == levels[0], -1., 1.).reshape(-1, 1)


def factorial(y, first, second):
    one = np.ones((len(y), 1))
    a, b = contrast(first), contrast(second)
    ab = a*b
    full = np.column_stack((one, a, b, ab))
    return {'factor1': nested(y, np.column_stack((one, b, ab)), full),
            'factor2': nested(y, np.column_stack((one, a, ab)), full),
            'interaction': nested(y, np.column_stack((one, a, b)), full)}


def effect(frame, score):
    human = frame.loc[frame.HR.str.lower().str.startswith('h'), score].dropna().to_numpy()
    robo = frame.loc[~frame.HR.str.lower().str.startswith('h'), score].dropna().to_numpy()
    n1, n2 = len(human), len(robo)
    variance = ((n1-1)*np.var(human, ddof=1)+(n2-1)*np.var(robo, ddof=1))/(n1+n2-2)
    d = (robo.mean()-human.mean())/np.sqrt(variance)
    vd = (n1+n2)/(n1*n2)+d*d/(2*(n1+n2-2))
    return {'human': {'n': n1, 'mean': float(human.mean()), 'sd': float(np.std(human, ddof=1))},
            'robo': {'n': n2, 'mean': float(robo.mean()), 'sd': float(np.std(robo, ddof=1))},
            'd_robo_minus_human': float(d), 'approximate_d_variance': float(vd),
            'approximate_ci95': [float(d-1.96*np.sqrt(vd)), float(d+1.96*np.sqrt(vd))]}


def raw_composite(frame):
    items = []
    for i in [1, 2, 3]:
        columns = [f'rightToExcludeHuman[perm{i}]', f'rightToExcludeAlgo[perm{i}]']
        assert (frame[columns].notna().sum(axis=1) <= 1).all()
        items.append(frame[columns].sum(axis=1, min_count=1))
    raw = pd.concat(items, axis=1)
    missing_by_item = [int(v) for v in raw.isna().sum()]
    raw.iloc[:, 2] = 6-raw.iloc[:, 2]
    return raw.mean(axis=1), {'missing_by_item': missing_by_item,
                              'participants_with_incomplete_items': int(raw.isna().any(axis=1).sum())}


def binary(frame):
    n, algo = len(frame), int(frame.choice_algo.sum())
    counts = np.array([n-algo, algo])
    value, p = stats.chisquare(counts)
    table = pd.crosstab(frame['sin'], frame.choice_algo)
    c, cp, df, _ = stats.chi2_contingency(table, correction=False)
    r = 2*algo/n-1
    d = 2*r/np.sqrt(1-r*r)
    vd = 4/(n*(1-r*r)**2)
    return {'n': n, 'algo': algo, 'human': n-algo, 'algorithm_share': algo/n,
            'goodness_of_fit_50_percent': {'chi_squared': float(value), 'df': 1, 'p': float(p)},
            'stock_type_contingency': {'row_labels': [int(v) for v in table.index],
                                       'columns': [int(v) for v in table.columns], 'counts': table.values.tolist(),
                                       'chi_squared': float(c), 'df': int(df), 'p': float(cp)},
            'phi_to_d_conversion': float(d), 'delta_method_d_variance': float(vd)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook', type=Path)
    args = parser.parse_args()
    allowed = {'id', 'HR', 'penalty', 'sincon', 'sin', 'EI', 'choice_algo', 'right', 'right1', 'right2',
               'right3', 'right3_rec', 'eright', 'oright'}
    frames = {i: pd.read_excel(args.workbook, sheet_name=f'Study {i}',
                              usecols=lambda c: c in allowed or str(c).startswith('rightToExclude')) for i in range(1, 6)}
    long = pd.read_excel(args.workbook, sheet_name='Study 3 mixed',
                         usecols=lambda c: c in {'id', 'HR', 'EI', 'right'})
    out = {'scope': 'Independent numerical reanalysis of current public workbook. One participant per study-level analysis; no rows or identifiers emitted.',
           'workbook': {'bytes': args.workbook.stat().st_size, 'sha256': hashlib.sha256(args.workbook.read_bytes()).hexdigest()},
           'studies': {}, 'study3_long': {'rows': len(long), 'participants': int(long.id.nunique()),
                                         'rows_per_participant': {str(k): int(v) for k, v in long.groupby('id').size().value_counts().items()}}}
    for i in [1, 2]:
        frame = frames[i]
        factor = 'penalty' if i == 1 else 'sincon'
        raw, missing = raw_composite(frame)
        frame['raw_available_item_mean'] = raw
        stored = frame[['right1', 'right2', 'right3_rec']].mean(axis=1)
        out['studies'][str(i)] = {'n': len(frame), 'participants': int(frame.id.nunique()),
            'factor_levels': {c: sorted(frame[c].unique().tolist()) for c in ['HR', factor]},
            'published_composite': effect(frame, 'right'),
            'factorial_type_iii': factorial(frame.right.to_numpy(), frame.HR, frame[factor]),
            'missing_item_checks': {**missing,
                'right1_outside_1_to_5': int(((frame.right1 < 1) | (frame.right1 > 5)).sum()),
                'stored_mean_matches_derived_items': bool(np.allclose(stored, frame.right)),
                'stored_mean_differs_from_raw_available_mean': int((~np.isclose(raw, frame.right)).sum())},
            'raw_available_mean_sensitivity': effect(frame, 'raw_available_item_mean')}
        out['studies'][str(i)]['raw_available_mean_factorial'] = factorial(raw.to_numpy(), frame.HR, frame[factor])
    f3 = frames[3]
    f3['participant_mean'] = f3[['eright', 'oright']].mean(axis=1)
    difference = (f3.oright-f3.eright).to_numpy()
    one, a = np.ones((len(f3), 1)), contrast(f3.HR)
    diff_model = np.column_stack((one, a))
    t = stats.ttest_1samp(difference, 0)
    out['studies']['3'] = {'n': len(f3), 'participants': int(f3.id.nunique()),
        'exclusion': effect(f3, 'eright'), 'heavier_investment': effect(f3, 'oright'),
        'participant_mean': effect(f3, 'participant_mean'),
        'between_driver_on_participant_means': nested(f3.participant_mean.to_numpy(), one, diff_model),
        'within_main_adjusted_sum_contrast': nested(difference, a, diff_model),
        'within_main_unadjusted_paired': {'t': float(t.statistic), 'df': len(f3)-1, 'p': float(t.pvalue)},
        'driver_by_operation_interaction': nested(difference, one, diff_model)}
    out['studies']['3']['pooled_trial_standardizer'] = effect(long, 'right')
    for i in [4, 5]:
        out['studies'][str(i)] = binary(frames[i])
    out['pooled_4_5'] = binary(pd.concat([frames[4], frames[5]], ignore_index=True))
    # These are transparent alternative reconstructions, not recovered author output.
    ds = np.array([out['studies'][str(i)]['published_composite']['d_robo_minus_human'] if i in [1, 2]
                   else out['studies']['3']['participant_mean']['d_robo_minus_human'] if i == 3
                   else out['studies'][str(i)]['phi_to_d_conversion'] for i in range(1, 6)])
    variances = np.array([out['studies'][str(i)]['published_composite']['approximate_d_variance'] if i in [1, 2]
                         else out['studies']['3']['participant_mean']['approximate_d_variance'] if i == 3
                         else out['studies'][str(i)]['delta_method_d_variance'] for i in range(1, 6)])
    weights = 1/variances
    mean, se = float(np.sum(weights*ds)/weights.sum()), float(np.sqrt(1/weights.sum()))
    printed_ds = np.array([-.25, -.58, -.81, .08, -.30])
    printed_widths = np.array([.37, .22, .22, .30, .29])
    pw = 1/(printed_widths/(2*1.96))**2
    pooled_d = out['studies']['3']['pooled_trial_standardizer']['d_robo_minus_human']
    human_n, robo_n = (out['studies']['3']['participant_mean'][g]['n'] for g in ['human', 'robo'])
    hybrid_d, hybrid_v = ds.copy(), variances.copy()
    hybrid_d[2] = pooled_d
    hybrid_v[2] = (human_n+robo_n)/(human_n*robo_n)+pooled_d**2/(2*(human_n+robo_n-2))
    hw = 1/hybrid_v
    out['conditional_meta_reconstructions'] = {
        'one_effect_per_participant_level_study': {'d': ds.tolist(), 'variances': variances.tolist(),
            'fixed_mean': mean, 'ci95': [mean-1.96*se, mean+1.96*se]},
        'rounded_table2_ci_inversion': {'fixed_mean': float(np.sum(pw*printed_ds)/pw.sum())},
        'pooled_trial_standardizer_with_participant_count_variance': {
            'fixed_mean': float(np.sum(hw*hybrid_d)/hw.sum()),
            'study3_d': float(pooled_d), 'study3_variance': float(hybrid_v[2]),
            'note': 'A further explicit estimator, not recovered author code. Standardization across repeated trials and the sampling-unit count are separate choices.'},
        'note': 'These specify alternative estimators. Study 3 repeated outcomes and binary-choice conversions need explicit treatment. Neither is asserted to be the uniquely corrected published meta-analysis.'}
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
