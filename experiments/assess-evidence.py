#!/usr/bin/env python3
"""Apply draft protocols to explicitly sourced, manually coded observations."""
import argparse
import json
from pathlib import Path
from evidence_core import assess, load_spec

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='JSON object with observations and optional protocol_ids')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--protocol-version', type=int, choices=[1, 2], default=2)
    args = parser.parse_args()
    try:
        case = json.loads(Path(args.input).read_text())
        result = assess(load_spec(args.protocol_version), case['observations'], case.get('protocol_ids'))
        text = json.dumps(result, ensure_ascii=False, indent=2)+'\n'
        if args.output:
            with args.output.open('x') as stream: stream.write(text)
        else: print(text, end='')
    except (ValueError, KeyError, OSError) as exc:
        raise SystemExit('Cannot assess: '+str(exc)) from exc
