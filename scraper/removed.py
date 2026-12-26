"""Leads the user asked to remove (past sales / old leads).

Nothing here removes a lead by date. data/purged_doc_numbers.json is written only by
_purge_past_leads.py, when the user asks for a cleanup; this keeps a later scrape from
bringing those leads back. A listed lead returns if it shows a sale date that has not passed.
"""
import json
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

LIST_PATH = Path("data/purged_doc_numbers.json")
FILES = [Path("dashboard/records.json"), Path("data/records.json"), Path("docs/records.json")]


def _upcoming(rec):
    try:
        sale = datetime.strptime(str(rec.get("sale_date", "")).strip(), "%m/%d/%Y").date()
    except ValueError:
        return False
    return sale >= datetime.now(ZoneInfo("America/Chicago")).date()


def drop_removed(records):
    if not LIST_PATH.exists():
        return records
    ids = set(json.loads(LIST_PATH.read_text(encoding="utf-8")))
    return [r for r in records if r.get("doc_number") not in ids or _upcoming(r)]


def dump_like(path, records):
    """Write records in the same layout the file already has."""
    old = path.read_text(encoding="utf-8")
    pretty = re.match(r"\[\r?\n( *)\{", old)
    opts = {"ensure_ascii": old.isascii()}
    if pretty:
        opts["indent"] = len(pretty.group(1))
    elif '": ' not in old[:300]:
        opts["separators"] = (",", ":")
    path.write_text(json.dumps(records, **opts), encoding="utf-8")


def main():
    for path in FILES:
        if not path.exists():
            continue
        records = json.loads(path.read_text(encoding="utf-8"))
        kept = drop_removed(records)
        print(f"{path}: {len(records)} records, {len(records) - len(kept)} previously removed leads dropped again")
        if len(kept) != len(records):
            dump_like(path, kept)


if __name__ == "__main__":
    main()
