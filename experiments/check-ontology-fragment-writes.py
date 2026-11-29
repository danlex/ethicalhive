#!/usr/bin/env python3
"""Regression checks for cross-record anchors during targeted ontology updates."""
import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest
import yaml

spec=importlib.util.spec_from_file_location('corpus',Path(__file__).with_name('pdf-corpus-review.py'))
corpus=importlib.util.module_from_spec(spec);spec.loader.exec_module(corpus)

ORIGINAL='''meta:
  name: fixture
relation_types: {}
modes:
- id: owner
  authors: &people
  - A. Researcher
  name: Owner
- id: untouched
  name: "Preserve formatting" # exact-byte sentinel
- id: dependent
  authors: *people
  name: Dependent
'''

class FragmentWriteTests(unittest.TestCase):
    def save(self,original,ontology,changed,new_ids=()):
        before=corpus.ONTOLOGY
        try:
            with tempfile.TemporaryDirectory() as directory:
                corpus.ONTOLOGY=Path(directory)/'ontology.yaml'
                corpus.ONTOLOGY.write_text(original)
                corpus.save_ontology(original,ontology,changed,set(new_ids))
                return corpus.ONTOLOGY.read_text()
        finally:corpus.ONTOLOGY=before

    def test_anchor_owner_update_preserves_dependent_authors_and_unrelated_bytes(self):
        ontology=yaml.safe_load(ORIGINAL)
        ontology['modes'][0]['name']='Updated owner'
        result=self.save(ORIGINAL,ontology,['owner'])
        self.assertEqual(yaml.safe_load(result),ontology)
        self.assertIn('- id: untouched\n  name: "Preserve formatting" # exact-byte sentinel\n',result)
        self.assertNotIn('*people',result)

    def test_alias_user_update_keeps_untouched_anchor_owner(self):
        ontology=yaml.safe_load(ORIGINAL)
        ontology['modes'][2]['name']='Updated dependent'
        result=self.save(ORIGINAL,ontology,['dependent'])
        self.assertEqual(yaml.safe_load(result),ontology)
        self.assertIn('  authors: &people\n  - A. Researcher\n',result)

    def test_new_shared_values_do_not_create_cross_fragment_anchors(self):
        ontology=yaml.safe_load(ORIGINAL)
        authors=['B. Researcher']
        ontology['modes'].extend([{'id':'new-one','authors':authors},{'id':'new-two','authors':authors}])
        result=self.save(ORIGINAL,ontology,[],['new-one','new-two'])
        self.assertEqual(yaml.safe_load(result),ontology)
        self.assertNotIn('&id001',result)
        edited=copy.deepcopy(ontology)
        edited['modes'][-2]['name']='Later update'
        self.assertEqual(yaml.safe_load(self.save(result,edited,['new-one'])),edited)

    def test_semantic_mismatch_does_not_replace_file(self):
        ontology=yaml.safe_load(ORIGINAL)
        ontology['modes'][1]['name']='Unlisted mutation'
        with self.assertRaisesRegex(AssertionError,'semantics'):
            self.save(ORIGINAL,ontology,[])

if __name__=='__main__':unittest.main()
