#!/usr/bin/env python3
"""Compare each arXiv reference in the two papers with official arXiv metadata.

Usage: python3 experiments/compare-arxiv-references.py metadata.json
where metadata.json comes from experiments/check-manuscript-citations.py --output. Prints mismatches only."""
import json,re,sys,unicodedata
d=json.load(open(sys.argv[1]))
got={r['id'].split('v')[0]:r for r in d['records']}
norm=lambda s:re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip()
for paper,marker in (('paper/benchmark-paper.md','# References'),('paper/ontology-paper.md','# References')):
    refs=open(paper).read().split(marker)[-1].split('# Appendix A')[0]
    entries=[e for e in re.split(r'\n\s*\n|\n(?=- |\d+\. |\[)',refs) if re.search(r'arXiv[: ]+\d{4}\.\d{4,5}',e,re.I)]
    print(f'== {paper}: {len(entries)} arXiv references')
    for e in entries:
        aid=re.search(r'arXiv[: ]+(\d{4}\.\d{4,5})',e,re.I)[1]
        r=got.get(aid)
        if not r: print('  NOT FOUND ON ARXIV',aid,e[:120].replace('\n',' ')); continue
        t=norm(r['title']); title_ok=t[:40] in norm(e)
        sur=norm(r['authors'][0].split()[-1]); author_ok=sur in norm(e)
        if not (title_ok and author_ok):
            print('  MISMATCH',aid,'| arXiv:',r['title'][:90],'/',r['authors'][0],'| paper:',e.strip()[:200].replace('\n',' '))
print('ids resolved:',len(got))
