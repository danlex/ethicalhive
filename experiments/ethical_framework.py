"""Render the charter and evaluation categories from their canonical sources."""
from collections import Counter
from html import escape
from pathlib import Path
import json
import re

import yaml

ROOT = Path(__file__).resolve().parents[1]
CARTA_CROSSWALK = ROOT / 'ontology/ethical-carta-crosswalk.json'


def evaluation_counts(modes, known):
    counts = Counter()
    unassigned = 0
    for mode in modes:
        labels = mode.get('violates') or []
        if not labels:
            unassigned += 1
            continue
        if len(labels) != 1 or labels[0] not in known:
            raise ValueError(f"Expected one known primary evaluation label: {mode['id']}")
        counts[labels[0]] += 1
    if sum(counts.values()) + unassigned != len(modes):
        raise ValueError('Assigned and unassigned records must partition the catalogue')
    return counts, unassigned


def framework():
    charter = (ROOT / 'contracts/ethical-principles.md').read_text()
    ethical = []
    for match in re.finditer(r'^## ([1-6])\. ([^\n]+)\n\n(.*?)(?=^## |\Z)', charter, re.M | re.S):
        ethical.append({'name': match[2], 'statement': ' '.join(match[3].split())})
    if len(ethical) != 6:
        raise ValueError('The normative charter must contain six numbered principles')
    ontology = yaml.safe_load((ROOT / 'ontology/ethical-ai.yaml').read_text())
    categories = ontology['principles']
    known = {p['id'] for p in categories}
    counts, _ = evaluation_counts(ontology['modes'], known)
    if len(categories) != 7:
        raise ValueError('The evaluation framework must contain seven categories')
    return ethical, [{**p, 'count': counts[p['id']]} for p in categories]


def carta():
    text = (ROOT / 'contracts/ethical-ai-carta.md').read_text(encoding='utf-8')
    matches = list(re.finditer(r'^## Article (\d+) ([^\n]+)\n\n(.*?)(?=\n\n|\Z)', text, re.M | re.S))
    if [int(match[1]) for match in matches] != list(range(1, 9)):
        raise ValueError('The Carta must contain eight ordered articles')
    return [{'name': match[2], 'statement': ' '.join(match[3].split())} for match in matches]


def render_framework():
    _, categories = framework()
    ethical = carta()
    romans = ('I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII')
    cards = '\n'.join(
        f'      <div class="cx-card"><p class="idx">{romans[i]}</p>'
        f'<h3>{escape(p["name"])}</h3><p>{escape(p["statement"])}</p></div>'
        for i, p in enumerate(ethical))
    principles = f'''<section class="cx-sec" id="principles">
  <div class="cx-in">
    <span class="cx-badge">The charter</span>
    <h2 class="cx-h2">Ethical AI Carta</h2>
    <p class="cx-sub">Eight principles derived from the EthicalAI ontology. They describe what an AI system owes to the people who use it and the people affected by its decisions.</p>
    <div class="cx-cards">
{cards}
    </div>
    <p class="cx-more"><a href="https://github.com/danlex/ethicalhive/blob/main/contracts/ethical-ai-carta.md" target="_blank" rel="noopener">Read the full Carta →</a> · <a href="#evaluation-categories">See the seven evaluation categories</a></p>
  </div>
</section>'''
    evaluation_cards = '\n'.join(
        f'      <div class="cx-card" data-principle="{escape(p["id"])}">'
        f'<h3>{escape(p["name"])}</h3><p>{escape(p["statement"])}</p></div>'
        for p in categories)
    crosswalk = json.loads(CARTA_CROSSWALK.read_text(encoding='utf-8'))
    if [row['charter'] for row in crosswalk['rows']] != list(range(1, len(ethical) + 1)):
        raise ValueError('The Carta crosswalk must cover all articles in order')
    names = {p['id']: p['name'] for p in categories}
    crosswalk_rows = ''.join('<tr><th scope="row">'+escape(ethical[row['charter']-1]['name'])+'</th><td>'+escape(', '.join(names[c] for c in row['categories']))+'</td><td>'+escape(row['indicator'])+'</td><td>'+escape(row['accountable_role'])+'</td><td>'+escape(row['gap'])+'</td></tr>' for row in crosswalk['rows'])
    evaluation = f'''<section class="cx-sec" id="evaluation-categories">
  <div class="cx-in">
    <span class="cx-badge">Evaluation</span>
    <h2 class="cx-h2">Seven Categories for Evaluating AI Behavior</h2>
    <p class="cx-sub">Use these categories to examine an AI response or action: what it claims, how it expresses confidence, what it does, and how it responds to people. The framework remains useful as new behaviours and evidence are added to the catalogue.</p>
    <div class="cx-cards">
{evaluation_cards}
    </div>
    <details class="charter-crosswalk"><summary>How the Carta connects to practical checks</summary>
      <p>These proposed checks connect each article to evaluation categories and evidence. Fairness, privacy, and remedy also require contextual review.</p>
      <div style="overflow-x:auto"><table><caption>Carta articles, evaluation categories, evidence and responsibility</caption><thead><tr><th>Carta principle</th><th>Categories</th><th>What to inspect</th><th>Accountable role</th><th>Coverage gap</th></tr></thead><tbody>{crosswalk_rows}</tbody></table></div>
      <p><a href="ethical-carta-crosswalk.json">Download the Carta crosswalk</a> · <a href="episode-assessment.schema.json">Episode assessment schema</a> · <a href="experiments/reference-lab.html">Reference study prototype</a></p>
    </details>
    <p class="cx-more"><a href="paper/ontology-paper.html">Read the ontology paper →</a> · <a href="#catalogue">Explore the behaviour catalogue</a></p>
  </div>
</section>'''
    return principles, evaluation
