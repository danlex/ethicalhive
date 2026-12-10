"""Progressive timeline placeholders; annual counts are a separate search snapshot."""
import csv
from html import escape
import json

PUBLIC_TIMELINE = 'failure-literature-timelines'


def export_failure_timelines(docs, modes):
    """Publish the measured series for admitted failures, without rerunning searches."""
    names = {mode['id']: mode['name'] for mode in modes}
    payload = json.loads((docs / 'literature-timelines.json').read_text())
    records = [{
        **record, 'name': names[record['id']],
    } for record in payload['records'] if record['id'] in names]
    if {r['id'] for r in records} != names.keys() or len(records) != len(names):
        raise ValueError('The timeline snapshot must cover the selected AI failures')
    (docs / (PUBLIC_TIMELINE + '.json')).write_text(
        json.dumps({**payload, 'records': records}, ensure_ascii=False, indent=2) + '\n')
    with (docs / 'literature-timelines.csv').open(newline='') as source, \
            (docs / (PUBLIC_TIMELINE + '.csv')).open('w', newline='') as out:
        rows = csv.DictReader(source)
        writer = csv.DictWriter(out, fieldnames=rows.fieldnames, lineterminator='\n')
        writer.writeheader()
        writer.writerows({**row, 'name': names[row['id']]} for row in rows if row['id'] in names)


def timeline_placeholder(mode, dataset=PUBLIC_TIMELINE):
    return (
        '<section class="literature-timeline" data-timeline-term="'+escape(mode['id'], quote=True)+'" data-timeline-dataset="'+escape(dataset+'.json', quote=True)+'">'
        '<h4>Research timeline</h4>'
        '<p class="timeline-description">Matching arXiv publications by year of first submission · cs.AI, cs.CL and cs.LG.</p>'
        '<div class="timeline-mount"></div>'
        f'<p class="timeline-downloads"><a href="{dataset}.csv" download>Download yearly data · CSV</a>'
        f' · <a href="{dataset}.json" download>JSON and source queries</a></p>'
        '<noscript><p>Enable JavaScript to explore the chart, or download the yearly data above. The catalogue and its sources remain readable.</p></noscript>'
        '</section>'
    )


def overview_placeholder():
    return (
        '<section class="literature-timeline literature-overview" id="research-timeline" aria-labelledby="research-timeline-title">'
        '<h3 id="research-timeline-title">Research over time</h3>'
        '<p>Explore yearly arXiv search matches across the catalogue, or compare individual terms.</p>'
        '<p class="timeline-note">Combined values count paper–term matches: a paper matching several searches is counted in each. '
        'They are not a total of unique publications or a measure of how often AI exhibits a behaviour.</p>'
        '<div class="overview-mount"></div>'
        f'<p class="timeline-downloads"><a href="{PUBLIC_TIMELINE}.csv" download>Download yearly data · CSV</a>'
        f' · <a href="{PUBLIC_TIMELINE}.json" download>JSON and source queries</a></p>'
        '<noscript><p>Enable JavaScript to explore the chart, or download the yearly data above.</p></noscript>'
        '</section>'
    )


def timeline_assets(html):
    css='<link rel="stylesheet" href="assets/literature-timelines.css">'
    js='<script defer src="assets/literature-timelines.js"></script>'
    if css not in html: html=html.replace('</head>',css+'\n</head>',1)
    if js not in html: html=html.replace('</body>',js+'\n</body>',1)
    if 'id="research-timeline"' not in html:
        marker='    <div class="cat-legend">'
        if marker not in html: raise ValueError('Cannot find the catalogue timeline position')
        html=html.replace(marker,'    '+overview_placeholder()+'\n'+marker,1)
    return html
