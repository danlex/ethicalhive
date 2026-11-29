#!/usr/bin/env python3
"""Guard against mixing search queries, dates and incomplete annual totals."""
import copy
import hashlib
import importlib.util
from pathlib import Path
import unittest
from urllib.parse import urlencode

import yaml

spec = importlib.util.spec_from_file_location('sync_counts', Path(__file__).with_name('sync-literature-counts.py'))
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


class CountSyncTests(unittest.TestCase):
    def setUp(self):
        query = 'all:anchoring AND (cat:cs.AI OR cat:cs.CL OR cat:cs.LG)'
        self.mode = {'id': 'anchoring', 'name': 'Anchoring', 'definition': 'Keep unchanged.',
                     'literature_search': {'database': 'arXiv', 'count': 3,
                       'queried_at': '2025-11-01T00:00:00Z',
                       'url': 'https://export.arxiv.org/api/query?' + urlencode({'search_query': query})}}
        self.record = {'id': 'anchoring', 'database': 'arXiv', 'query': query,
                       'query_hash': hashlib.sha256(query.encode()).hexdigest(),
                       'status': 'complete', 'start_year': 2024, 'end_year': 2025,
                       'queried_at': '2025-11-22T00:00:00Z', 'total': 5,
                       'years': [{'year': 2024, 'count': 2}, {'year': 2025, 'count': 3}]}

    def test_newer_snapshot_updates_only_search_count_and_date(self):
        updates = sync.updates_for([self.mode], [self.record])
        original = yaml.safe_dump({'modes': [self.mode]}, sort_keys=False)
        updated = sync.rewrite_search_fields(original, updates)
        expected = copy.deepcopy(self.mode)
        expected['literature_search'].update(count=5, queried_at=self.record['queried_at'])
        self.assertEqual(yaml.safe_load(updated), {'modes': [expected]})
        self.assertEqual(updates[0]['before']['count'], 3)
        self.assertEqual(sync.updates_for([expected], [self.record]), [])

    def test_unavailable_series_does_not_become_zero(self):
        self.record.update(status='unavailable', total=None, years=None)
        self.assertEqual(sync.updates_for([self.mode], [self.record]), [])

    def test_older_annual_snapshot_cannot_roll_back_a_newer_row(self):
        self.mode['literature_search']['queried_at'] = '2025-11-23T00:00:00Z'
        self.assertEqual(sync.updates_for([self.mode], [self.record]), [])

    def test_conflicting_total_at_same_date_is_rejected(self):
        self.mode['literature_search']['queried_at'] = self.record['queried_at']
        with self.assertRaisesRegex(ValueError, 'Conflicting totals'):
            sync.updates_for([self.mode], [self.record])

    def test_different_query_is_rejected(self):
        self.record['query'] += ' OR all:other'
        with self.assertRaisesRegex(ValueError, 'Different source/query'):
            sync.updates_for([self.mode], [self.record])

    def test_truncated_or_inconsistent_annual_series_is_rejected(self):
        for change in ({'total': 6}, {'years': self.record['years'][:1]}):
            record = {**self.record, **change}
            with self.assertRaisesRegex(ValueError, 'Invalid annual totals'):
                sync.updates_for([self.mode], [record])


if __name__ == '__main__':
    unittest.main()
