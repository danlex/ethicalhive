#!/usr/bin/env python3
"""Rebuild the current site sequentially; shared homepage writers must not race."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
COMMANDS = [
    ['python3', 'experiments/build-reference-study.py', '--write'],
    ['python3', 'experiments/build-catalogue.py', '--write'],
    ['python3', 'experiments/build-ontology-map.py'],
    ['python3', 'experiments/paper-index.py'],
    ['python3', 'experiments/build-research-papers.py', '--source', 'ontology-paper.md'],
    ['python3', 'experiments/build-paper-page.py'],
    ['python3', 'experiments/build-publication-metadata.py', '--write']]

if __name__ == '__main__':
    for command in COMMANDS:
        subprocess.run(command, cwd=ROOT, check=True)
