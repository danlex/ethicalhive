"""Read a local AI Incident Database (AIID) snapshot export.

The AIID publishes weekly MongoDB snapshots at
https://incidentdatabase.ai/research/snapshots/ . Each archive contains CSV
exports of incidents and of the editors' taxonomy classifications (GMF, CSETv1,
MIT). This module reads those CSVs from an extracted snapshot directory.

The raw snapshot is not committed to this repository; only incident IDs, our
own mappings and aggregate counts are. Cite the database as McGregor (2021),
IAAI-21, and individual incidents via https://incidentdatabase.ai/cite/<id>.
"""
import csv
import json
import sys
from pathlib import Path

csv.field_size_limit(sys.maxsize)

SNAPSHOT = {
    'archive': 'backup-20261207100658.tar.bz2',
    'url': 'https://pub-72b2b2fc36ec423189843747af98f80e.r2.dev/backup-20261207100658.tar.bz2',
    'sha256': '050dfebdd1a3c809e7492988df65cd5ba388d0e9e4f966c6fe6e0eee9cfb3893',
    'snapshot_date': '2026-12-07',
}


def _rows(path):
    with open(path, newline='', encoding='utf-8') as fh:
        return list(csv.DictReader(fh))


def _list_field(value):
    """GMF/MIT multi-value fields are JSON arrays or comma lists."""
    value = (value or '').strip()
    if not value:
        return []
    if value.startswith('['):
        try:
            return [str(v).strip() for v in json.loads(value) if str(v).strip()]
        except json.JSONDecodeError:
            pass
    return [v.strip() for v in value.split(',') if v.strip()]


def load(snapshot_dir):
    """Return incidents and published classifications keyed by incident id."""
    d = Path(snapshot_dir)
    duplicates = {int(r['duplicate_incident_number'])
                  for r in _rows(d / 'duplicates.csv')}
    incidents = {}
    for r in _rows(d / 'incidents.csv'):
        iid = int(r['incident_id'])
        if iid in duplicates:
            continue
        incidents[iid] = {
            'id': iid,
            'date': r['date'],
            'title': r['title'].strip(),
            'description': r['description'].strip(),
            'deployer': _list_field(r['Alleged deployer of AI system']),
            'developer': _list_field(r['Alleged developer of AI system']),
        }
    gmf = {}
    for r in _rows(d / 'classifications_GMF.csv'):
        if r.get('Published', '').lower() != 'true':
            continue
        gmf[int(r['Incident ID'])] = {
            'known_failure': _list_field(r['Known AI Technical Failure']),
            'potential_failure': _list_field(r['Potential AI Technical Failure']),
            'known_goal': _list_field(r['Known AI Goal']),
            'known_technology': _list_field(r['Known AI Technology']),
        }
    mit = {}
    for r in _rows(d / 'classifications_MIT.csv'):
        if r.get('Published', '').lower() != 'true':
            continue
        mit[int(r['Incident ID'])] = {
            'domain': r['Risk Domain'].strip(),
            'subdomain': r['Risk Subdomain'].strip(),
            'additional': _list_field(r['Additional Subdomains']),
            'entity': r['Entity'].strip(),
            'intent': r['Intent'].strip(),
            'human_corrected': r.get('Human Corrected', '').strip().lower() == 'true',
        }
    return incidents, gmf, mit
