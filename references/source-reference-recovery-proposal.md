# Temporary source-reference build proposal

This proposal is inactive. No GitHub Actions workflow is installed by this draft. It requires the user's approval before activation.

The managed workspace disconnected after the original source checks and browser checks passed. A temporary, branch-specific build would regenerate the site from the recovered source patch, rerun ontology and source-integrity checks and the browser checks at 393, 768 and 1440 pixels, then commit the generated files to `ontology/source-paper-and-book-references`.

The workflow requests `contents: write` so it can commit generated site files to that feature branch. It does not access repository secrets or modify main directly. After successful validation, the temporary workflow and recovery script would be removed before the PR is merged. Publishing would then use the existing GitHub Pages deployment.

Automatic approval review rejected installing this workflow without explicit authorization because it can automatically commit and push to the repository. Restoring the existing workspace would allow the ordinary local build/push workflow instead.

```yaml
name: Recover ontology source references
on:
  push:
    branches:
      - ontology/source-paper-and-book-references
permissions:
  contents: write
concurrency:
  group: ontology-source-reference-recovery
  cancel-in-progress: false
jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.ref_name }}
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - name: Install build and browser dependencies
        run: python -m pip install PyYAML==6.0.2 playwright
      - name: Regenerate and validate ontology source references
        run: python experiments/_recover_source_references.py
      - name: Commit validated generated files
        run: |
          git config user.name 'github-actions[bot]'
          git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
          git add docs ontology/ethical-ai.yaml references/source-reference-visibility-2026-11-28.json
          if git diff --cached --quiet; then
            exit 0
          fi
          git commit -m 'Build and validate paper and book source references'
          git push origin HEAD:ontology/source-paper-and-book-references
```
