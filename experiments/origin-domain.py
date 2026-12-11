"""Derive a controlled `origin_domain` for every ontology record from its free-text `origin`.

`origin` stays as written (a provenance note). `origin_domain` is one of DOMAINS,
chosen from the first field named in `origin` (the text before the first '/').
Rules are ordered; the first matching rule wins. Unmatched values fail loudly.

Usage: python3 -I experiments/origin-domain.py [--write | --check | --table]
"""
import argparse
import collections
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ONTO = ROOT / 'ontology/ethical-ai.yaml'

DOMAINS = {
    'cognitive-neuroscience': 'Cognitive neuroscience',
    'psychology': 'Psychology',
    'social-science': 'Social science and economics',
    'philosophy-and-ethics': 'Philosophy and ethics',
    'human-factors-and-hci': 'Human factors and human-computer interaction',
    'ai-research': 'AI and machine-learning research',
    'software-engineering': 'Software engineering',
    'alignment': 'AI alignment',
    'mixed': 'Mixed',
}

# (domain, substrings tested against the lower-cased primary field), first match wins.
RULES = [
    ('cognitive-neuroscience', ['cognitive-neuroscience', 'neuropsych']),
    ('software-engineering', ['software-engineering']),
    ('mixed', ['mixed']),
    ('alignment', ['alignment']),
    ('ai-research', ['llm ', 'neural language', 'medical ai', 'computer-system', 'ai moral', 'ai-assisted']),
    ('human-factors-and-hci', ['human factors', 'human–computer', 'human–robot', 'human–ai', 'human–automation',
                               'human–machine', 'participatory design', 'social robotics', 'cognitive systems engineering',
                               'technology acceptance', 'technology-use', 'technology attitudes', 'digital choice',
                               'trust research', 'proposed human–ai']),
    ('philosophy-and-ethics', ['philosoph', 'ethic', 'epistemolog', 'moral responsibility', 'responsibility theory',
                               'normative', 'research integrity', 'robot ethics', 'ai governance', 'moral epistemology']),
    ('social-science', ['sociolog', 'econom', 'public administration', 'public-administration', 'public health',
                        'institutional', 'science and technology', 'information studies', 'sociotechnical',
                        'social theory', 'technology assessment', 'medical education', 'professional learning',
                        'indirect reciprocity', 'negotiation research', 'decision theory', 'social exchange',
                        'accounting', 'labor']),
    ('psychology', ['psycholog', 'cognit', 'moral', 'social', 'personality', 'decision', 'judgment', 'reasoning',
                    'attribution', 'affect', 'metacognition', 'motivation', 'perception', 'intergroup', 'aggression',
                    'learning', 'communication', 'fairness', 'emotion', 'categorization', 'identity', 'mind',
                    'causal', 'regulatory-focus', 'prosocial', 'advice', 'explanation', 'bilingual', 'educational',
                    'environmental', 'developmental', 'piagetian', 'behavio', 'act-r', 'trust', 'risk', 'interpersonal',
                    'human action', 'human embodied', 'preferences', 'theory']),
]


def domain_for(origin):
    primary = (origin or '').split('/')[0].strip().lower() + ' '
    for dom, keys in RULES:
        if any(k in primary for k in keys):
            return dom
    return None


def load():
    loader = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)
    return yaml.load(ONTO.read_text(), Loader=loader)


def expected(data):
    out, unmatched = {}, []
    for m in data['modes']:
        if not m.get('origin'):
            continue
        d = domain_for(m['origin'])
        if d is None:
            unmatched.append((m['id'], m['origin']))
        out[m['id']] = d
    return out, unmatched


def write(exp):
    lines = ONTO.read_text().splitlines(keepends=True)
    out, cur, in_modes = [], None, False
    for line in lines:
        if line == 'modes:\n':
            in_modes = True
        elif in_modes and re.match(r'^[a-z_]+:', line):
            in_modes = False
        m = re.match(r'- id: (\S+)\n$', line) if in_modes else None
        if m:
            cur = m.group(1)
        if in_modes and cur and line.startswith('  origin_domain:'):
            continue
        out.append(line)
        if in_modes and cur and line.startswith('  origin:') and exp.get(cur):
            # origin may wrap onto continuation lines; insert after them
            out.append(('__ORIGIN_DOMAIN__', cur))
    text_lines = []
    i = 0
    while i < len(out):
        item = out[i]
        if isinstance(item, tuple):
            j = len(text_lines)
            text_lines.append(item)
        else:
            text_lines.append(item)
        i += 1
    # move each marker past continuation lines of the origin value
    final = []
    pending = None
    for item in text_lines:
        if isinstance(item, tuple):
            pending = item[1]
            continue
        if pending and not item.startswith('    '):
            final.append(f'  origin_domain: {exp[pending]}\n')
            pending = None
        final.append(item)
    if pending:
        final.append(f'  origin_domain: {exp[pending]}\n')
    ONTO.write_text(''.join(final))


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--write', action='store_true')
    g.add_argument('--check', action='store_true')
    g.add_argument('--table', action='store_true')
    args = ap.parse_args()
    data = load()
    exp, unmatched = expected(data)
    if unmatched:
        print('unmatched origin values:')
        for mid, o in unmatched:
            print(f'  {mid}: {o}')
        sys.exit(1)
    if args.table:
        by = collections.defaultdict(collections.Counter)
        for m in data['modes']:
            if m.get('origin'):
                by[exp[m['id']]][m['origin'].split('/')[0].strip()] += 1
        for dom in DOMAINS:
            print(f'## {dom} ({sum(by[dom].values())})')
            for k, v in by[dom].most_common():
                print(f'  {v:4d} {k}')
        return
    if args.write:
        write(exp)
        data = load()
    errors = []
    for m in data['modes']:
        want = exp.get(m['id'])
        if m.get('origin_domain') != want:
            errors.append(f"{m['id']}: origin_domain {m.get('origin_domain')!r}, expected {want!r}")
        if m.get('origin_domain') and m['origin_domain'] not in DOMAINS:
            errors.append(f"{m['id']}: unknown origin_domain {m['origin_domain']!r}")
    if errors:
        print('\n'.join(errors[:20]))
        sys.exit(1)
    counts = collections.Counter(m.get('origin_domain') for m in data['modes'])
    print('origin_domain ok:', dict(counts.most_common()))


if __name__ == '__main__':
    main()
