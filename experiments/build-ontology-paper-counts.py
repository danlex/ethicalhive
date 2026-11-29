#!/usr/bin/env python3
"""Build the paper's dated expanded-release inventory from its pinned commit."""
import argparse

from ontology_paper_counts import SOURCE, inventory_section, read_manuscript


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    metadata, _ = read_manuscript()
    original = SOURCE.read_text()
    prefix = original.split('\n# Appendix C.', 1)[0].rstrip()
    updated = prefix + '\n\n' + inventory_section(metadata)
    if args.write:
        if updated != original:
            SOURCE.write_text(updated)
        print('Built the ontology paper inventory from its pinned release; historical cohorts preserved.')
    else:
        assert updated == original, 'Run build-ontology-paper-counts.py --write'
        print('PASS: expanded release inventory matches its immutable ontology source.')


if __name__ == '__main__':
    main()
