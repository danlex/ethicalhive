#!/usr/bin/env python3
"""Align current citation, homepage and sitemap metadata with canonical sources.

Historical paper inventories and archive pages retain their own dates and metadata.
The existing root licence is retained; this script does not adopt new licence terms.
"""
import argparse
import json
from html import escape as html_escape
from pathlib import Path
import re
from xml.sax.saxutils import escape

import yaml
from supporting_concepts import VIEW_PUBLISHED_ON

ROOT = Path(__file__).resolve().parents[1]


def paper_metadata(name):
    text = (ROOT/'paper'/name).read_text()
    return yaml.safe_load(text.split('---\n', 2)[1])


def generated_files():
    ontology = yaml.load((ROOT/'ontology/ethical-ai.yaml').read_text(), Loader=yaml.CSafeLoader)
    meta = ontology['meta']
    resource = paper_metadata('ontology-paper.md')
    methods = paper_metadata('benchmark-paper.md')
    if not (ROOT/'LICENSE').read_text().startswith('MIT License\n') or meta['license'] != 'MIT':
        raise ValueError('Review the root licence and current metadata together before changing terms')
    cff = (ROOT/'CITATION.cff').read_text()
    for key, value in {'title': resource['title'], 'version': str(meta['version']),
                       'date-released': str(meta['updated']), 'license': meta['license']}.items():
        cff, count = re.subn(r'^'+re.escape(key)+r':[^\n]*',
                            lambda _: key+': '+json.dumps(value), cff, count=1, flags=re.M)
        if count != 1:
            raise ValueError('Missing citation metadata field: '+key)
    homepage = (ROOT/'docs/index.html').read_text()
    pattern = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
    match = pattern.search(homepage)
    if not match:
        raise ValueError('Homepage structured metadata not found')
    structured = json.loads(match[2])
    modified = max(str(meta['updated']), str(resource['date']), VIEW_PUBLISHED_ON)
    article = next(item for item in structured['@graph'] if item.get('@type') == 'TechArticle')
    article['dateModified'] = modified
    description='AI failure behaviours and related research concepts in separate catalogues, with source evidence and limits.'
    for item in structured['@graph']:
        if item.get('@type') in ('WebSite','TechArticle'):
            item['description']=description
    block = match[1]+'\n'+json.dumps(structured, ensure_ascii=False, indent=2)+'\n'+match[3]
    homepage = homepage[:match.start()]+block+homepage[match.end():]
    homepage=re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*("\s*/?>)',
                    lambda item:item[1]+html_escape(description,quote=True)+item[2],homepage)
    versions = json.loads((ROOT/'experiments/paper-versions.json').read_text())
    version_date = max(version['date'] for paper in versions['papers'] for version in paper['versions'])
    pages = [('', modified), ('ontology-map.html', str(meta['updated'])),
             ('paper/ontology-paper.html', str(resource['date'])),
             ('paper/benchmark-paper.html', str(methods['date'])), ('papers.html', version_date),
             ('experiments/reference-lab.html', '2026-12-01'),
             ('experiments/evidence-checks.html', '2026-12-01'),
             ('ethical-ai-carta.html', '2026-12-04')]
    base = meta['homepage'].rstrip('/')+'/'
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, date in pages:
        if not (ROOT/'docs'/(path or 'index.html')).is_file():
            raise ValueError('Sitemap target does not exist: '+path)
        sitemap += ['  <url>', '    <loc>'+escape(base+path)+'</loc>',
                    '    <lastmod>'+date+'</lastmod>', '  </url>']
    sitemap.append('</urlset>')
    return {ROOT/'CITATION.cff': cff, ROOT/'docs/index.html': homepage,
            ROOT/'docs/sitemap.xml': '\n'.join(sitemap)+'\n'}


def write_metadata():
    for path,content in generated_files().items():
        if path.read_text()!=content:
            path.write_text(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if args.write:
        write_metadata()
    else:
        for path, content in generated_files().items():
            assert path.read_text() == content, 'Stale metadata: '+str(path.relative_to(ROOT))
    print('Updated current publication metadata.' if args.write else
          'PASS: current citation, licence, homepage revision and sitemap metadata agree.')


if __name__ == '__main__':
    main()
