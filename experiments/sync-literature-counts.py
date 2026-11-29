#!/usr/bin/env python3
"""Align catalogue search totals with newer, complete annual snapshots.

Run with --write before rebuilding the catalogue and map. No searches are run,
annual counts are never inferred, and earlier row snapshots remain in an audit
record. Without --write, exit 1 when a newer recorded snapshot needs applying.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, urlparse

import yaml

ROOT = Path(__file__).resolve().parents[1]


def updates_for(modes, records):
    by_id = {record['id']: record for record in records}
    if len(by_id) != len(records) or set(by_id) != {mode['id'] for mode in modes}:
        raise ValueError('Annual snapshot IDs do not match the catalogue')
    updates = []
    for mode in modes:
        record = by_id[mode['id']]
        if record['status'] != 'complete':
            continue
        search = mode['literature_search']
        query = parse_qs(urlparse(search['url']).query).get('search_query', [''])[0]
        if (search['database'] != 'arXiv' or record['database'] != 'arXiv'
                or not query or record['query'] != query
                or record['query_hash'] != hashlib.sha256(query.encode()).hexdigest()):
            raise ValueError('Different source/query: ' + mode['id'])
        points = record['years']
        if (not isinstance(points, list)
                or [p['year'] for p in points] != list(range(record['start_year'], record['end_year'] + 1))
                or any(type(p['count']) is not int or p['count'] < 0 for p in points)
                or type(record['total']) is not int
                or sum(p['count'] for p in points) != record['total']):
            raise ValueError('Invalid annual totals: ' + mode['id'])
        before = {key: search[key] for key in ('count', 'queried_at')}
        after = {'count': record['total'], 'queried_at': record['queried_at']}
        old_date = datetime.fromisoformat(before['queried_at'].replace('Z', '+00:00')) if before['queried_at'] else None
        new_date = datetime.fromisoformat(after['queried_at'].replace('Z', '+00:00'))
        if old_date and new_date < old_date:
            continue  # A historical annual series must not roll a newer row back.
        if old_date == new_date and before['count'] != after['count']:
            raise ValueError('Conflicting totals for the same snapshot: ' + mode['id'])
        if before != after:
            updates.append({'id': mode['id'], 'name': mode['name'], 'before': before,
                            'after': after, 'query_hash': record['query_hash']})
    return updates


def rewrite_search_fields(original, updates):
    text = original
    for update in updates:
        pattern = re.compile(r'^- id: ' + re.escape(update['id']) + r'\n.*?(?=^- id: |\Z)', re.M | re.S)
        match = pattern.search(text)
        if not match:
            raise ValueError('Missing ontology record: ' + update['id'])
        block = match[0]
        search = re.search(r'^  literature_search:\n.*?(?=^  \S|\Z)', block, re.M | re.S)
        if not search:
            raise ValueError('Missing search block: ' + update['id'])
        fragment = search[0]
        for field, value in update['after'].items():
            scalar = str(value) if type(value) is int else json.dumps(value)
            fragment, count = re.subn(r'^    ' + field + r':[^\n]*', '    ' + field + ': ' + scalar, fragment, count=1, flags=re.M)
            if count != 1:
                raise ValueError('Missing search field: ' + update['id'] + '/' + field)
        block = block[:search.start()] + fragment + block[search.end():]
        text = text[:match.start()] + block + text[match.end():]
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    ontology_path = ROOT / 'ontology/ethical-ai.yaml'
    timeline_path = ROOT / 'docs/literature-timelines.json'
    original = ontology_path.read_text()
    ontology = yaml.safe_load(original)
    timeline = json.loads(timeline_path.read_text())
    updates = updates_for(ontology['modes'], timeline['records'])
    print(json.dumps({'catalogue_records': len(ontology['modes']),
                      'annual_series': dict(Counter(r['status'] for r in timeline['records'])),
                      'snapshots_to_align': len(updates),
                      'numeric_totals_to_align': sum(u['before']['count'] != u['after']['count'] for u in updates)}))
    if not updates:
        return
    if not args.write:
        raise SystemExit(1)
    updated = rewrite_search_fields(original, updates)
    by_id = {mode['id']: mode for mode in ontology['modes']}
    for update in updates:
        by_id[update['id']]['literature_search'].update(update['after'])
    if yaml.safe_load(updated) != ontology:
        raise ValueError('The rewrite changed unrelated ontology data')
    now = datetime.now(timezone.utc)
    audit_path = ROOT / ('references/literature-count-sync-' + now.date().isoformat() + '.json')
    if audit_path.exists():
        audit_path = audit_path.with_name(audit_path.stem + '-' + now.strftime('%H%M%S%f') + '.json')
    audit = {'date': now.isoformat(timespec='seconds'),
             'scope': 'Reuse complete, matching-query annual snapshots for catalogue row totals. No new provider searches or behaviour evidence.',
             'source': 'docs/literature-timelines.json', 'updates': updates}
    # Preserve the previous row counts and dates before changing either public view.
    with audit_path.open('x') as stream:
        stream.write(json.dumps(audit, ensure_ascii=False, indent=2) + '\n')
    ontology_path.write_text(updated)
    for record in timeline['records']:
        search = by_id[record['id']]['literature_search']
        record.update(catalogue_total=search['count'], catalogue_queried_at=search['queried_at'])
    timeline['built_at'] = now.isoformat(timespec='seconds')
    timeline_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + '\n')
    print('Aligned recorded search snapshots; rebuild catalogue and ontology map.')


if __name__ == '__main__':
    main()
