"""Analyse model-coded AIID incidents against the failure catalogue and the MIT crosswalk.

Usage:
  python3 -I experiments/aiid-analyse.py <snapshot_dir> <codes_dir> --out experiments/aiid

Reads <codes_dir>/<coder>-batch-NN.jsonl for coders 'sonnet' and 'haiku', validates them,
writes <out>/codes.jsonl (both coders, merged per incident) and <out>/results.json,
and prints a summary.
"""
import argparse
import collections
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aiid_snapshot  # noqa: E402

CODERS = ('sonnet', 'haiku')
SCOPES = ('ai-behaviour', 'human-misuse', 'deployment-decision', 'insufficient-info')


def kappa(a, b, labels):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = collections.Counter(a), collections.Counter(b)
    pe = sum(ca[l] * cb[l] for l in labels) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 2), round(c + h, 2))


def load_codes(codes_dir, coder, valid_ids, sample):
    codes = {}
    for f in sorted(Path(codes_dir).glob(f'{coder}-batch-*.jsonl')):
        for line in f.read_text().splitlines():
            if not line.strip():
                continue
            c = json.loads(line)
            iid = int(c['incident_id'])
            assert iid in sample, (coder, iid)
            assert c['scope'] in SCOPES, (coder, iid, c['scope'])
            recs = c.get('records') or []
            if c['scope'] != 'ai-behaviour':
                recs = []
            for r in recs:
                assert r['id'] in valid_ids, (coder, iid, r['id'])
                assert r.get('fit') in ('exact', 'partial'), (coder, iid, r)
            codes[iid] = {'scope': c['scope'], 'records': recs[:3],
                          'proposed_failure': c.get('proposed_failure') if not recs else None,
                          'rationale': c.get('rationale', '')}
    missing = sorted(set(sample) - set(codes))
    assert not missing, (coder, 'missing', missing)
    return codes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('snapshot_dir')
    ap.add_argument('codes_dir')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    out = Path(args.out)

    sample = json.loads((out / 'sample.json').read_text())['incident_ids']
    valid = {l.split('\t')[0] for l in (out / 'catalogue-compact.tsv').read_text().splitlines()[1:]}
    names = {l.split('\t')[0]: l.split('\t')[1]
             for l in (out / 'catalogue-compact.tsv').read_text().splitlines()[1:]}
    crosswalk = json.loads((out / 'crosswalk-mit.json').read_text())
    cw = {s['mit']: set(s['records']) | set(s.get('related', [])) for s in crosswalk['subdomains']}
    incidents, _, mit = aiid_snapshot.load(args.snapshot_dir)

    codes = {c: load_codes(args.codes_dir, c, valid, sample) for c in CODERS}

    merged = []
    for iid in sample:
        m = mit.get(iid, {})
        merged.append({'incident_id': iid, 'date': incidents[iid]['date'],
                       'mit_subdomain': m.get('subdomain'), 'mit_entity': m.get('entity'),
                       **{c: codes[c][iid] for c in CODERS}})
    with open(out / 'codes.jsonl', 'w', encoding='utf-8') as fh:
        for row in merged:
            fh.write(json.dumps(row, ensure_ascii=False) + '\n')

    res = {'n': len(sample), 'coders': list(CODERS)}
    sa = [codes['sonnet'][i]['scope'] for i in sample]
    ha = [codes['haiku'][i]['scope'] for i in sample]
    res['scope_counts'] = {c: dict(collections.Counter(codes[c][i]['scope'] for i in sample))
                           for c in CODERS}
    res['scope_agreement'] = sum(x == y for x, y in zip(sa, ha))
    res['scope_kappa'] = round(kappa(sa, ha, SCOPES), 2)
    # binary: AI behaviour vs not
    sb = [x == 'ai-behaviour' for x in sa]
    hb = [x == 'ai-behaviour' for x in ha]
    res['ai_behaviour_binary_kappa'] = round(kappa(sb, hb, (True, False)), 2)

    both = [i for i in sample if codes['sonnet'][i]['scope'] == codes['haiku'][i]['scope'] == 'ai-behaviour']
    either = [i for i in sample if 'ai-behaviour' in (codes['sonnet'][i]['scope'], codes['haiku'][i]['scope'])]
    res['ai_behaviour_both'] = len(both)
    res['ai_behaviour_either'] = len(either)
    res['ai_behaviour_share_both_ci'] = wilson(len(both), len(sample))

    def ids(c, i):
        return {r['id'] for r in codes[c][i]['records']}

    def first(c, i):
        r = codes[c][i]['records']
        return r[0]['id'] if r else None

    covered_both = [i for i in both if ids('sonnet', i) and ids('haiku', i)]
    exact_both = [i for i in both
                  if any(r['fit'] == 'exact' for r in codes['sonnet'][i]['records'])
                  and any(r['fit'] == 'exact' for r in codes['haiku'][i]['records'])]
    overlap = [i for i in both if ids('sonnet', i) & ids('haiku', i)]
    top1 = [i for i in both if first('sonnet', i) and first('sonnet', i) == first('haiku', i)]
    res['covered_by_both'] = len(covered_both)
    res['covered_ci'] = wilson(len(covered_both), len(both))
    res['exact_by_both'] = len(exact_both)
    res['exact_ci'] = wilson(len(exact_both), len(both))
    res['record_overlap'] = len(overlap)
    res['record_overlap_ci'] = wilson(len(overlap), len(both))
    res['top1_same'] = len(top1)
    res['no_match'] = {c: [{'incident_id': i, 'proposed_failure': codes[c][i]['proposed_failure']}
                           for i in sample if codes[c][i]['scope'] == 'ai-behaviour'
                           and not codes[c][i]['records']] for c in CODERS}

    freq = collections.Counter()
    for i in both:
        for rid in ids('sonnet', i) & ids('haiku', i):
            freq[rid] += 1
    anyfreq = collections.Counter()
    for c in CODERS:
        for i in sample:
            for rid in ids(c, i):
                anyfreq[rid] += 1
    res['records_agreed'] = [{'id': k, 'name': names[k], 'incidents': v} for k, v in freq.most_common()]
    res['records_any_coder'] = [{'id': k, 'name': names[k], 'codes': v} for k, v in anyfreq.most_common()]
    res['distinct_records_used'] = len(anyfreq)

    # MIT comparison
    mit_ai = [i for i in sample if mit.get(i, {}).get('entity') == 'AI']
    res['mit_entity_ai'] = len(mit_ai)
    res['mit_entity_ai_and_both_ai_behaviour'] = len(set(mit_ai) & set(both))
    consistent = 0
    checked = 0
    for i in covered_both:
        sub = mit.get(i, {}).get('subdomain')
        if sub not in cw:
            continue
        checked += 1
        if (ids('sonnet', i) | ids('haiku', i)) & cw[sub]:
            consistent += 1
    res['crosswalk_checked'] = checked
    res['crosswalk_consistent'] = consistent
    res['mit_subdomain_by_scope'] = {}
    for i in sample:
        sub = mit.get(i, {}).get('subdomain') or 'unclassified'
        key = 'both ai-behaviour' if i in both else 'other'
        res['mit_subdomain_by_scope'].setdefault(sub, collections.Counter())[key] += 1
    res['mit_subdomain_by_scope'] = {k: dict(v) for k, v in sorted(
        res['mit_subdomain_by_scope'].items(), key=lambda kv: -sum(kv[1].values()))}

    (out / 'results.json').write_text(json.dumps(res, indent=2, ensure_ascii=False) + '\n')
    for k in ('n', 'scope_counts', 'scope_agreement', 'scope_kappa', 'ai_behaviour_binary_kappa',
              'ai_behaviour_both', 'ai_behaviour_either', 'ai_behaviour_share_both_ci',
              'covered_by_both', 'covered_ci', 'exact_by_both', 'exact_ci', 'record_overlap',
              'record_overlap_ci', 'top1_same', 'distinct_records_used', 'mit_entity_ai',
              'mit_entity_ai_and_both_ai_behaviour', 'crosswalk_checked', 'crosswalk_consistent'):
        print(f'{k}: {res[k]}')
    print('\nrecords agreed (both coders, same incident):')
    for r in res['records_agreed'][:25]:
        print(f"  {r['incidents']:3d}  {r['id']}  ({r['name']})")
    print('\nno-match proposals:')
    for c in CODERS:
        for x in res['no_match'][c]:
            print(f"  {c} #{x['incident_id']}: {json.dumps(x['proposed_failure'], ensure_ascii=False)[:220]}")
    print('\nMIT subdomain by scope:')
    for k, v in res['mit_subdomain_by_scope'].items():
        print(f'  {v}  {k}')


if __name__ == '__main__':
    main()
