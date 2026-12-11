"""Profile an extracted AIID snapshot: sizes, years, GMF failure labels, MIT subdomains.

Usage: python3 -I experiments/aiid-profile.py <snapshot_dir> [--json OUT]
"""
import argparse
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aiid_snapshot  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('snapshot_dir')
    ap.add_argument('--json')
    args = ap.parse_args()
    incidents, gmf, mit = aiid_snapshot.load(args.snapshot_dir)

    years = collections.Counter(i['date'][:4] for i in incidents.values())
    known = collections.Counter(f for g in gmf.values() for f in g['known_failure'])
    potential = collections.Counter(f for g in gmf.values() for f in g['potential_failure'])
    sub = collections.Counter(m['subdomain'] for m in mit.values())
    entity = collections.Counter(m['entity'] for m in mit.values())
    out = {
        'snapshot': aiid_snapshot.SNAPSHOT,
        'incidents': len(incidents),
        'gmf_classified': len(gmf),
        'gmf_with_known_failure': sum(1 for g in gmf.values() if g['known_failure']),
        'mit_classified': len(mit),
        'mit_human_corrected': sum(1 for m in mit.values() if m['human_corrected']),
        'years': dict(sorted(years.items())),
        'gmf_known_failure': dict(known.most_common()),
        'gmf_potential_failure': dict(potential.most_common()),
        'mit_subdomain': dict(sub.most_common()),
        'mit_entity': dict(entity.most_common()),
    }
    if args.json:
        Path(args.json).write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n')
    for k in ('incidents', 'gmf_classified', 'gmf_with_known_failure',
              'mit_classified', 'mit_human_corrected'):
        print(f'{k}: {out[k]}')
    print('years:', out['years'])
    for k in ('gmf_known_failure', 'gmf_potential_failure', 'mit_subdomain', 'mit_entity'):
        print(f'\n## {k} ({len(out[k])} labels)')
        for label, n in list(out[k].items())[:60]:
            print(f'{n:5d}  {label}')


if __name__ == '__main__':
    main()
