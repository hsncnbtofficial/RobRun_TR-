"""Merge work/batch_*_tr.json into data/strings_tr.json ("Table::key" -> Turkish).

Literal escape sequences such as "\\u24e6" in the English source are restored in the
Turkish text (the game unescapes them itself), so both use the exact same form.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"
TR_JSON = ROOT / "data" / "strings_tr.json"

units = json.loads((WORK / "units.json").read_text(encoding="utf-8"))
tr_all = json.loads(TR_JSON.read_text(encoding="utf-8")) if TR_JSON.exists() else {}
added = 0
for f in sorted(WORK.glob("batch_*_tr.json")):
    en = json.loads((WORK / f.name.replace("_tr.json", "_en.json")).read_text(encoding="utf-8"))
    for n, text in json.loads(f.read_text(encoding="utf-8")).items():
        for esc in re.findall(r"\\u[0-9a-fA-F]{4}", en[n]["en"]):
            text = text.replace(chr(int(esc[2:], 16)), esc)
        for key in units[n]:
            if key not in tr_all:
                added += 1
            tr_all[key] = text
TR_JSON.write_text(json.dumps(tr_all, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"toplam çeviri: {len(tr_all)} (yeni: {added}) -> {TR_JSON}")

# Record which English text every translation now matches, so the next game update can
# detect re-worded strings (tools/prep_batches.py). Only short hashes are stored, no game text.
import hashlib  # noqa: E402
EN_JSON = ROOT / "data" / "strings_en.json"
HASHES = ROOT / "data" / "strings_src_hash.json"
en_all = json.loads(EN_JSON.read_text(encoding="utf-8"))
hashes = {f"{t}::{e['key']}": hashlib.sha1(e["en"].encode("utf-8")).hexdigest()[:12]
          for t, entries in en_all.items() for e in entries.values() if f"{t}::{e['key']}" in tr_all}
HASHES.write_text(json.dumps(hashes, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
print(f"parmak izi kaydedildi: {len(hashes)} metin -> {HASHES}")
