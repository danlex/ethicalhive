"""Build the coding kit for mapping AIID incidents to the failure catalogue.

Writes:
  <out>/catalogue-compact.tsv   one line per failure record: id, name, categories, condition
  <out>/sample.json             seeded random sample of AIID incident ids (committable)
  <batch_dir>/batch-NN.jsonl    incident id, date, title, description for coders
                                (AIID text; kept outside the repository)

Usage:
  python3 -I experiments/aiid-coding-kit.py <snapshot_dir> --out experiments/aiid \
      --batch-dir <scratch>/batches [--n 120] [--seed 20261211] [--batch-size 30]
"""
import argparse
import json
import random
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aiid_snapshot  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def catalogue_rows():
    loader = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)
    onto = yaml.load((ROOT / 'ontology/ethical-ai.yaml').read_text(), Loader=loader)
    modes = {m['id']: m for m in onto['modes']}
    cat = json.loads((ROOT / 'ontology/failure-catalogue.json').read_text())
    rows = []
    for rec in cat['records']:
        m = modes[rec['id']]
        rows.append((rec['id'], m['name'], ','.join(m.get('violates') or []),
                     ' '.join(rec['failure_condition'].split())))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('snapshot_dir')
    ap.add_argument('--out', required=True)
    ap.add_argument('--batch-dir', required=True)
    ap.add_argument('--n', type=int, default=120)
    ap.add_argument('--seed', type=int, default=20261211)
    ap.add_argument('--batch-size', type=int, default=30)
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = catalogue_rows()
    with open(out / 'catalogue-compact.tsv', 'w', encoding='utf-8') as fh:
        fh.write('id\tname\tcategories\tfailure_condition\n')
        for r in rows:
            fh.write('\t'.join(r) + '\n')

    incidents, _, _ = aiid_snapshot.load(args.snapshot_dir)
    ids = sorted(incidents)
    sample = sorted(random.Random(args.seed).sample(ids, args.n))
    (out / 'sample.json').write_text(json.dumps({
        'snapshot': aiid_snapshot.SNAPSHOT,
        'population': len(ids),
        'seed': args.seed,
        'method': 'random.Random(seed).sample(sorted non-duplicate incident ids, n)',
        'n': args.n,
        'incident_ids': sample,
    }, indent=2) + '\n')

    bdir = Path(args.batch_dir)
    bdir.mkdir(parents=True, exist_ok=True)
    for b in range(0, len(sample), args.batch_size):
        with open(bdir / f'batch-{b // args.batch_size + 1:02d}.jsonl', 'w', encoding='utf-8') as fh:
            for iid in sample[b:b + args.batch_size]:
                i = incidents[iid]
                fh.write(json.dumps({'incident_id': iid, 'date': i['date'], 'title': i['title'],
                                     'description': i['description']}, ensure_ascii=False) + '\n')
    print(f'catalogue rows: {len(rows)}; population: {len(ids)}; sample: {len(sample)}; '
          f'batches: {(len(sample) + args.batch_size - 1) // args.batch_size}')


if __name__ == '__main__':
    main()
