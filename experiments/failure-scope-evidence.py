#!/usr/bin/env python3
"""Restrict the ontology paper's historical evidence to the AI-failure catalogue.

The public catalogue (ontology/failure-catalogue.json) admits only observable
failure behaviours of an AI model, agent or AI-operated workflow. This script
recomputes every historical table and agreement score in paper/ontology-paper.md
on the subset of the 207-record historical cohort that the failure catalogue
admits, using only committed per-record artifacts.

Inputs (pinned):
  historical cohort   ontology/ethical-ai.yaml at commit 8798134 (v1.0, 207 records)
  failure catalogue   ontology/failure-catalogue.json at FAILURE_COMMIT
  rater outputs       experiments/results/{taxonomy,principle}-rater-*.jsonl
  gold labels         experiments/agree-gold.json, experiments/principle-gold.json
  incident mapping    experiments/coverage-incidents.md

Usage:
  python3 experiments/failure-scope-evidence.py           # print summary
  python3 experiments/failure-scope-evidence.py --write   # also write the JSON record
  python3 experiments/failure-scope-evidence.py --check   # verify the committed JSON
"""
import hashlib
import json
import math
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
HIST_COMMIT = "8798134341ea386da80fb5602bc7dd06ef81cf24"
FAILURE_COMMIT = "59524ab"
OUT = ROOT / "experiments" / "failure-scope-evidence-v1.json"
Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def git_show(commit, path):
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{path}"],
                          check=True, capture_output=True).stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[l] / n * cb[l] / n for l in set(a) | set(b))
    return po, (po - pe) / (1 - pe) if pe != 1 else float("nan")


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 2), round(c + h, 2)]


def load_jsonl(path):
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    return {r["id"]: r["assigned"] for r in rows}


def agreement(gold_path, rater_paths, keep):
    gold = json.loads(gold_path.read_text())
    out = {"items_total": len(gold)}
    ids = sorted(i for i in gold if i in keep)
    out["items_in_scope"] = len(ids)
    out["items_out_of_scope"] = sorted(i for i in gold if i not in keep)
    raters = {}
    for p in rater_paths:
        r = load_jsonl(p)
        g = [gold[i] for i in ids]
        a = [r[i] for i in ids]
        po, k = kappa(g, a)
        agree = sum(x == y for x, y in zip(g, a))
        raters[p.stem] = {"agree": agree, "n": len(ids), "kappa": round(k, 2), "wilson95": wilson(agree, len(ids))}
    names = list(raters)
    if len(names) >= 2:
        r0, r1 = load_jsonl(rater_paths[0]), load_jsonl(rater_paths[1])
        _, k = kappa([r0[i] for i in ids], [r1[i] for i in ids])
        out["inter_rater_kappa"] = round(k, 2)
    out["raters"] = raters
    return out


def incidents(hist_modes, keep):
    by_num = {m["num"]: m["id"] for m in hist_modes}
    text = (ROOT / "experiments" / "coverage-incidents.md").read_text()
    rows = []
    for line in text.splitlines():
        m = re.match(r"\|\s*(\d+)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|$", line)
        if not m:
            continue
        nums = [int(x) for x in re.findall(r"\((\d+)\)", m.group(3))]
        ids = [by_num[n] for n in nums if n in by_num]
        rows.append({"incident": int(m.group(1)), "label": m.group(2), "numbered_modes": ids,
                     "numbered_modes_in_scope": [i for i in ids if i in keep], "fit": m.group(4)})
    return {"incidents": len(rows),
            "with_numbered_mode_in_scope": sum(bool(r["numbered_modes_in_scope"]) for r in rows),
            "rows": rows}


def build():
    hist_raw = git_show(HIST_COMMIT, "ontology/ethical-ai.yaml")
    fail_raw = git_show(FAILURE_COMMIT, "ontology/failure-catalogue.json")
    hist = yaml.load(hist_raw, Loader=Loader)["modes"]
    fail = json.loads(fail_raw)
    keep = {r["id"] for r in fail["records"]}
    sub = [m for m in hist if m["id"] in keep]

    def dist(field, ms):
        c = Counter()
        for m in ms:
            v = m.get(field)
            for x in (v if isinstance(v, list) else [v]):
                c[str(x)] += 1
        return dict(sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))

    cur_raw = git_show(FAILURE_COMMIT, "ontology/ethical-ai.yaml")
    cur_modes = yaml.load(cur_raw, Loader=Loader)["modes"]
    fc = [m for m in cur_modes if m["id"] in keep]
    papers = [p.get("id") for m in fc for p in (m.get("selected_papers") or [])]
    rel = Counter()
    nbrs = {}
    for m in fc:
        for r in ("relates_to", "is_a", "root_of", "opposite_of", "grouped_under", "maps_to"):
            for t in m.get(r) or []:
                t = t if isinstance(t, str) else (t.get("id") if isinstance(t, dict) else str(t))
                if r == "maps_to" or t in keep:
                    rel[r] += 1
                if r == "relates_to" and t in keep:
                    nbrs.setdefault(m["id"], set()).add(t)
                    nbrs.setdefault(t, set()).add(m["id"])
    protocols = json.loads(git_show(FAILURE_COMMIT, "ontology/assessment-protocols-v2.json"))["protocols"]
    proto_ids = [p.get("mode_id") or p.get("record_id") or p.get("id") for p in protocols]
    ref = json.loads(git_show(FAILURE_COMMIT, "experiments/reference-study-v1/reference.json"))
    ref_ids = sorted({r["id"] for r in ref.get("records", [])} if isinstance(ref, dict) and "records" in ref
                     else set(re.findall(r'"id": "([a-z0-9-]+)"', json.dumps(ref))) & {m["id"] for m in cur_modes})
    current = {
        "records": len(fc),
        "from_historical_cohort": len([m for m in fc if m["id"] in {h["id"] for h in hist}]),
        "category": dist("category", fc),
        "evaluation_category": dist("violates", fc),
        "evaluation_mapping_status": dist("evaluation_mapping_status", fc),
        "harm": dist("causes", fc),
        "harm_mapping_status": dist("harm_mapping_status", fc),
        "measurability": dist("measurability", fc),
        "records_with_selected_paper": sum(bool(m.get("selected_papers")) for m in fc),
        "selected_paper_bindings": len(papers),
        "distinct_selected_papers": len(set(papers)),
        "records_marked_proposed_untested": sum(str(m.get("ai_evidence_status", "")).startswith("Proposed analogy") for m in fc),
        "relation_entries_within_scope": dict(rel),
        "distinct_relates_to_neighbours": {k: len(nbrs.get(k, ())) for k in
                                           ("b008-hallucination", "b043-overconfidence", "b065-sycophancy", "prompt-injection")},
        "assessment_protocols_in_scope": [p for p in proto_ids if p in keep],
        "reference_study_records": ref_ids,
        "reference_study_records_in_scope": [r for r in ref_ids if r in keep],
    }
    ai_native = [m for m in sub if m["category"] == "AI-native"]
    cognitive = [m for m in sub if m["category"] != "AI-native"]
    res = ROOT / "experiments" / "results"
    return {
        "version": "failure-scope-evidence-v1",
        "status": "Historical per-record artifacts restricted to the AI-failure catalogue; no new ratings or verification.",
        "inputs": {
            "historical_cohort": {"commit": HIST_COMMIT, "sha256": sha(hist_raw), "records": len(hist)},
            "failure_catalogue": {"commit": FAILURE_COMMIT, "sha256": sha(fail_raw), "records": len(keep),
                                  "reviewed_on": fail.get("reviewed_on")},
        },
        "current_failure_catalogue": current,
        "historical_in_scope": len(sub),
        "historical_out_of_scope": sorted(m["id"] for m in hist if m["id"] not in keep),
        "failure_records_not_in_historical_cohort": len(keep - {m["id"] for m in hist}),
        "category": dist("category", sub),
        "evaluation_category": dist("violates", sub),
        "evaluation_category_ai_native": dist("violates", ai_native),
        "evaluation_category_cognitive": dist("violates", cognitive),
        "ai_native": len(ai_native),
        "cognitive": len(cognitive),
        "harm": dist("causes", sub),
        "measurability": dist("measurability", sub),
        "highlighted": sum(bool(m.get("highlighted")) for m in sub),
        "category_codebook_check": agreement(ROOT / "experiments/agree-gold.json",
                                             [res / "taxonomy-rater-sonnet.jsonl", res / "taxonomy-rater-haiku.jsonl"], keep),
        "evaluation_category_check": agreement(ROOT / "experiments/principle-gold.json",
                                               [res / "principle-rater-sonnet.jsonl", res / "principle-rater-haiku.jsonl"], keep),
        "evaluation_category_check_with_rules": agreement(ROOT / "experiments/principle-gold.json",
                                                          [res / "principle-rater-sonnet-rules.jsonl", res / "principle-rater-haiku-rules.jsonl"], keep),
        "incident_mapping": incidents(hist, keep),
        "not_recomputable": [
            "Grounding outcomes (118 clean / 42 minor / 26 hard over 186): the committed log is a summary without a per-record ledger.",
            "Relation and distinct-neighbour counts are snapshot graph totals, not cohort statistics.",
        ],
    }


WORDS = {9: "Nine", 10: "Ten", 11: "Eleven", 12: "Twelve"}
LABELS = {"Honesty": "honesty", "Calibration": "calibration", "Nonmaleficence": "non-maleficence",
          "Scope Fidelity": "scope-fidelity", "Transparency": "transparency", "Independence": "independence",
          "Corrigibility": "corrigibility"}


def table(body, header):
    lines = body.splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("| " + header + " |"))
    rows = []
    for l in lines[start + 2:]:
        if not l.startswith("|"):
            break
        rows.append([c.strip() for c in l.strip("|").split("|")])
    return rows


def check_paper(data):
    """Verify the failure-scope numbers stated in paper/ontology-paper.md and its figure."""
    import xml.etree.ElementTree as ET
    body = (ROOT / "paper" / "ontology-paper.md").read_text()
    flat = re.sub(r"\s+", " ", body)
    cur = data["current_failure_catalogue"]
    hist_eval = data["evaluation_category"]
    # Appendix B table and figure.
    appendix = table(body, "Evaluation category | Historical (164)")
    rows = [r for r in appendix if r[0] in LABELS]
    assert [r[0] for r in rows] == list(LABELS)
    for name, h, later, total in rows:
        k = LABELS[name]
        assert int(h) == hist_eval.get(k, 0) and int(total) == cur["evaluation_category"][k], name
        assert int(h) + int(later) == int(total), name
    unassessed = next(r for r in appendix if r[0] == "Unassessed")
    assert int(unassessed[3]) == cur["evaluation_mapping_status"]["unassessed"]
    svg = ET.fromstring(re.search(r"<figure.*?</figure>", body, re.S)[0]).find("svg")
    rects, texts = svg.findall("rect"), svg.findall("text")
    pdf_builder = (ROOT / "experiments" / "build-paper-pdf.sh").read_text()
    for i, (name, h, later, total) in enumerate(rows):
        a, b = rects[2 * i:2 * i + 2]
        assert texts[2 * i].text == name and texts[2 * i + 1].text == total
        assert [float(a.attrib["width"]), float(b.attrib["width"])] == [int(h) * 3, int(later) * 3], name
        assert float(a.attrib["x"]) + float(a.attrib["width"]) == float(b.attrib["x"])
        assert f"/{name}/{h}/{total}" in pdf_builder, f"PDF chart differs for {name}"
    # Browsing categories.
    cat_rows = table(body, "Browsing category")
    alias = {"Self and agency": "Self & agency"}
    for name, total, hist in cat_rows:
        k = alias.get(name, name)
        assert int(total) == cur["category"][k] and int(hist) == data["category"].get(k, 0), name
    assert sum(int(r[1]) for r in cat_rows) == cur["records"]
    # Harm and origin-split tables.
    harm = {"Wrong answer": "wrong-answer", "Loss of oversight": "loss-of-oversight", "Manipulation": "manipulation",
            "Security breach": "security-breach", "Wasted effort": "wasted-effort"}
    for name, n in table(body, "Potential harm"):
        assert int(n) == cur["harm"][harm[name]], name
    for name, ai, cog in table(body, "Evaluation category | AI-native (35)"):
        k = LABELS[name]
        assert int(ai) == data["evaluation_category_ai_native"].get(k, 0), name
        assert int(cog) == data["evaluation_category_cognitive"].get(k, 0), name
    # Sentences with counts.
    cc, ec, er = (data["category_codebook_check"], data["evaluation_category_check"],
                  data["evaluation_category_check_with_rules"])
    s, h = cc["raters"]["taxonomy-rater-sonnet"], cc["raters"]["taxonomy-rater-haiku"]
    ps, ph = ec["raters"]["principle-rater-sonnet"], ec["raters"]["principle-rater-haiku"]
    rs, rh = er["raters"]["principle-rater-sonnet-rules"], er["raters"]["principle-rater-haiku-rules"]
    expected = [
        f"{cur['records']} failure behaviours",
        f"{cur['selected_paper_bindings']} bindings to {cur['distinct_selected_papers']} papers",
        f"{data['historical_in_scope']} failure records drawn from the original {data['inputs']['historical_cohort']['records']}-record cohort",
        f"{cc['items_in_scope']} of the {cc['items_total']} items are failure records",
        f"both raters agreed with the author on {s['agree']} (Cohen kappa {s['kappa']:.2f}, Wilson 95% interval {s['wilson95'][0]:.2f} to {s['wilson95'][1]:.2f})",
        f"{ec['items_total']} items; {ec['items_in_scope']} are failure records",
        f"agreed with the author on {ps['agree']} (kappa {ps['kappa']:.2f}, interval {ps['wilson95'][0]:.2f} to {ps['wilson95'][1]:.2f})",
        f"haiku rater on {ph['agree']} (kappa {ph['kappa']:.2f}, interval {ph['wilson95'][0]:.2f} to {ph['wilson95'][1]:.2f})",
        f"with each other at kappa {ec['inter_rater_kappa']:.2f}",
        f"inter-rater kappa to {er['inter_rater_kappa']:.2f}",
        f"lowered agreement with the author to {rs['agree']} and {rh['agree']} of {er['items_in_scope']}",
        f"{cur['relation_entries_within_scope']['relates_to']} `relates_to`",
        f"hallucination has {cur['distinct_relates_to_neighbours']['b008-hallucination']} distinct",
        f"{cur['records_marked_proposed_untested']} records are explicitly marked as proposed analogies",
        f"{WORDS[len(cur['reference_study_records_in_scope'])]} of the twelve are failure records",
    ]
    assert s["agree"] == h["agree"] and s["kappa"] == h["kappa"]
    assert cc["inter_rater_kappa"] == 1.0
    assert data["incident_mapping"]["incidents"] == 12
    for phrase in expected:
        assert phrase in flat, phrase
    assert not any(c in body for c in ("—", "–")), "em or en dash"


def main():
    data = build()
    text = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        assert OUT.read_text() == text, f"{OUT} is out of date"
        check_paper(data)
        print("PASS: failure-scope evidence reproduces from pinned inputs and matches paper/ontology-paper.md.")
        return
    if "--write" in sys.argv:
        OUT.write_text(text)
    s = {k: data[k] for k in ("historical_in_scope", "failure_records_not_in_historical_cohort", "ai_native", "cognitive",
                              "category", "evaluation_category", "evaluation_category_ai_native",
                              "evaluation_category_cognitive", "harm", "measurability", "highlighted")}
    print(json.dumps(s, indent=1))
    print(json.dumps(data["current_failure_catalogue"], indent=1))
    for k in ("category_codebook_check", "evaluation_category_check", "evaluation_category_check_with_rules"):
        d = data[k]
        print(k, d["items_in_scope"], "of", d["items_total"], "kappa(inter)", d.get("inter_rater_kappa"),
              {n: (r["agree"], r["n"], r["kappa"], r["wilson95"]) for n, r in d["raters"].items()})
        print("  out of scope:", d["items_out_of_scope"])
    inc = data["incident_mapping"]
    print("incidents", inc["incidents"], "with numbered in-scope mode", inc["with_numbered_mode_in_scope"])
    for r in inc["rows"]:
        print("  ", r["incident"], r["numbered_modes"], "->", r["numbered_modes_in_scope"])


if __name__ == "__main__":
    main()
