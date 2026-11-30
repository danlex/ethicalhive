# Publication, release and citation

## Licence and artifact scope

The existing root `LICENSE` is MIT. Repository-owned code, catalogue annotations
and documentation report that licence in the ontology metadata and `CITATION.cff`.
Linked or quoted third-party publications retain their own terms. No source paper
is relicensed by a catalogue citation.

Earlier suggestions to split catalogue data under CC-BY-4.0 and code under
Apache-2.0 were proposals, not adopted component licences. This consistency
correction retains the root MIT licence unchanged and removes contradictory
current metadata. Historical snapshots retain their original metadata and notes.

The ontology and citation metadata use the catalogue version. Paper editions,
such as v2.7 or v2.8, are a separate version series. Counts are inventory metadata,
not a measure of completeness, distinct mechanisms or scientific validation.

## Safe publication workflow

1. Edit the authoritative `ontology/ethical-ai.yaml` and the requested manuscript.
   Preserve stable IDs, access notes, unassigned mappings and dated study cohorts.
2. Run `python3 experiments/validate-ontology.py`.
3. Run `python3 experiments/build-catalogue.py --write` to rebuild the catalogue,
   bibliography coverage and JSON/CSV exports.
4. Run `python3 experiments/build-ontology-map.py` for both map views. Evidence
   notes use the same public JSON as the catalogue.
5. For a paper revision, run `python3 experiments/build-ontology-paper-counts.py
   --write`, `python3 experiments/build-research-papers.py`, and
   `python3 experiments/build-paper-page.py`. The count appendix uses its declared
   immutable snapshot; adding records does not enlarge historical evaluations.
6. Run `python3 experiments/build-publication-metadata.py --write` to align the
   citation version/date/licence, homepage revision date and sitemap.
7. Run the ontology, page, evidence, map and paper consistency checks. Inspect
   the site at mobile, tablet and desktop widths. Review the complete diff.
8. Commit a reviewed logical change. For paper revisions, add an archive entry
   in `experiments/paper-versions.json` pointing to the manuscript commit, then
   run `python3 experiments/build-paper-versions.py --version VERSION`.
9. Push and merge through the authorized publication workflow. Verify the live
   HTML, PDF, exports and assets against the merged files over HTTPS. A push
   alone is not evidence that deployment completed.

`experiments/build-ontology.py` is a historical one-time migration from legacy
TSV/JSON inputs. It is not part of a routine build. It requires `--output` with
a separate new file path and refuses the authoritative ontology or an existing
output file. Do not substitute that reconstruction for maintained records.

If an annual snapshot is newer than its matching row search, first run
`python3 experiments/sync-literature-counts.py --write`. It reuses recorded,
complete searches and preserves earlier counts; it does not invent annual data.

## Archival releases

Git tags, GitHub releases, DOI minting and external submissions are separate
publication actions. When requested, cite an immutable artifact and state its
version, date, evidence cohorts and licence. A changing website or branch is
useful for browsing, but does not replace the snapshot supporting a reported
research result. `CITATION.cff` describes the current resource; manuscripts pin
their own historical source commits.
