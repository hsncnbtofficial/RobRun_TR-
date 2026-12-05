"""Split untranslated, de-duplicated English texts into batch files for translation.

work/batch_NNN_en.json : {"<n>": {"en": text, "key": first key using it}}
work/units.json        : {"<n>": [list of "Table::key" that use this text]}
Translations go to work/batch_NNN_tr.json : {"<n>": "türkçe"}
"""
import json
import re
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"
BATCH = 150

import hashlib

en = json.loads((ROOT / "data" / "strings_en.json").read_text(encoding="utf-8"))
tr = json.loads((ROOT / "data" / "strings_tr.json").read_text(encoding="utf-8"))
# fingerprints of the English text each translation was made from (no game text is stored)
HASHES = ROOT / "data" / "strings_src_hash.json"
src_hash = json.loads(HASHES.read_text(encoding="utf-8")) if HASHES.exists() else {}
fingerprint = lambda s: hashlib.sha1(s.encode("utf-8")).hexdigest()[:12]

units = OrderedDict()           # english text -> list of keys
changed = 0
for table, entries in en.items():
    for _, e in entries.items():
        key = f"{table}::{e['key']}"
        if key in tr:
            if key not in src_hash or src_hash[key] == fingerprint(e["en"]):
                continue
            changed += 1        # English changed since it was translated -> translate again
        units.setdefault(e["en"], []).append(key)
print(f"İngilizcesi değişen çeviri: {changed}" + ("" if src_hash else " (parmak izi dosyası yok, kontrol edilemedi)"))

WORK.mkdir(exist_ok=True)
texts = list(units)
skip = [t for t in texts if not re.search(r"[A-Za-z]", t)]          # numbers/symbols only
texts = [t for t in texts if t not in skip]
meta = {}
for b in range(0, len(texts), BATCH):
    chunk = {}
    for n, t in enumerate(texts[b:b + BATCH], start=b):
        chunk[str(n)] = {"key": units[t][0].split("::", 1)[1], "en": t}
        meta[str(n)] = units[t]
    (WORK / f"batch_{b // BATCH:03d}_en.json").write_text(json.dumps(chunk, ensure_ascii=False, indent=0), encoding="utf-8")
(WORK / "units.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
print(f"satır: {sum(len(v) for v in units.values())}, benzersiz: {len(units)}, çevrilecek: {len(texts)}, "
      f"sembol (atlandı): {len(skip)}, parça: {(len(texts) + BATCH - 1) // BATCH}, karakter: {sum(map(len, texts))}")
