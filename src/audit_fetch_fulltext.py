"""Audit step 1: fetch the full text of every module seed source from Europe PMC.

Independent of the blinded AI module builder: this script takes only the PMCIDs
recorded in config/modules.yaml and stores the publisher XML verbatim, so that
the extraction can be re-done by a deterministic scanner (audit_extraction.py).

Usage:  python -I src/audit_fetch_fulltext.py
"""
import pathlib
import sys
import time
import urllib.request

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "audit" / "fulltext"
URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/{}/fullTextXML"

cfg = yaml.safe_load((ROOT / "config" / "modules.yaml").read_text(encoding="utf-8"))
OUT.mkdir(parents=True, exist_ok=True)

wanted = {}
for mid, m in cfg["modules"].items():
    for s in m["seed_sources"]:
        wanted.setdefault(s["pmcid"], []).append(f"{mid}:{s['id']}")

print(f"{len(wanted)} distinct PMCIDs across "
      f"{sum(len(v) for v in wanted.values())} module-source entries")

fails = []
for pmcid, slots in sorted(wanted.items()):
    dest = OUT / f"{pmcid}.xml"
    if dest.exists() and dest.stat().st_size > 2000:
        print(f"  cached  {pmcid}  {dest.stat().st_size:>8,} B  {','.join(slots)}")
        continue
    try:
        with urllib.request.urlopen(URL.format(pmcid), timeout=60) as r:
            body = r.read()
        if len(body) < 2000:
            raise ValueError(f"too short: {len(body)} B")
        dest.write_bytes(body)
        print(f"  fetched {pmcid}  {len(body):>8,} B  {','.join(slots)}")
    except Exception as exc:  # noqa: BLE001
        fails.append((pmcid, slots, repr(exc)))
        print(f"  FAILED  {pmcid}  {','.join(slots)}  {exc}")
    time.sleep(0.5)

if fails:
    print("\nFULL TEXT NOT RETRIEVED:")
    for pmcid, slots, exc in fails:
        print(f"  {pmcid}  {','.join(slots)}  {exc}")
    sys.exit(1)
print("\nall full texts present")
