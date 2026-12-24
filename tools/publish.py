#!/usr/bin/env python3
"""Add a firmware release to the catalog the update page reads.

  python tools/publish.py --app idle-rpg --name "Idle RPG" --version 2026.12.24 \
      --revision 73dc382 --manifest path/to/ota-images.json --notes "First release"

The manifest is the ota-images.json a StarTag build writes: one image per slot.
Commit and push afterwards; the page serves whatever is on the default branch.
"""
import argparse
import datetime
import json
from pathlib import Path
import re
import shutil
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog.json"
# Link addresses of the two slots in the current flash layout.
SLOT_BASES = {"a": 0x00408200, "b": 0x0047C200}
SLOT_PAYLOAD = 474624


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--app", required=True, help="catalog id, lower case with dashes")
    parser.add_argument("--name", help="display name, required for a new app")
    parser.add_argument("--description", help="one line shown on the app card")
    parser.add_argument("--version", required=True)
    parser.add_argument("--revision", default="", help="source revision the images were built from")
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--notes", default="")
    parser.add_argument("--date", default=datetime.date.today().isoformat())
    args = parser.parse_args()
    for label, value in (("app", args.app), ("version", args.version)):
        if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{0,39}", value):
            parser.error("%s must be lower-case letters, digits, dots and dashes" % label)

    catalog = json.loads(CATALOG.read_text(encoding="utf-8")) if CATALOG.exists() else {"apps": []}
    app = next((a for a in catalog["apps"] if a["id"] == args.app), None)
    if app is None:
        if not args.name:
            parser.error("--name is required for a new app")
        app = {"id": args.app, "name": args.name, "description": "", "releases": []}
        catalog["apps"].append(app)
    if args.name:
        app["name"] = args.name
    if args.description is not None:
        app["description"] = args.description
    if any(r["version"] == args.version for r in app["releases"]):
        parser.error("%s %s is already published" % (args.app, args.version))

    built = json.loads(args.manifest.read_text(encoding="utf-8"))
    sources = {entry["slot"]: Path(entry["path"]) for entry in built["images"]}
    if set(sources) != set(SLOT_BASES):
        parser.error("the manifest needs exactly one image for slot a and one for slot b")
    folder = ROOT / "firmware" / args.app / args.version
    images = []
    for slot, base in SLOT_BASES.items():
        payload = sources[slot].read_bytes()
        linked = struct.unpack_from("<I", payload, 0x24)[0]
        if linked != base:
            parser.error("%s is linked at 0x%08X, slot %s needs 0x%08X"
                         % (sources[slot], linked, slot.upper(), base))
        if len(payload) > SLOT_PAYLOAD:
            parser.error("%s is %u bytes, a slot holds %u" % (sources[slot], len(payload), SLOT_PAYLOAD))
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(sources[slot], folder / (slot + ".bin"))
        images.append({"slot": slot, "base": "0x%08X" % base,
                       "file": "firmware/%s/%s/%s.bin" % (args.app, args.version, slot),
                       "size": len(payload), "crc32": "%08x" % (zlib.crc32(payload) & 0xFFFFFFFF)})
    app["releases"].insert(0, {"version": args.version, "revision": args.revision,
                               "date": args.date, "notes": args.notes, "images": images})
    CATALOG.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("%s %s: %s" % (app["name"], args.version,
                         ", ".join("slot %s %u bytes" % (i["slot"].upper(), i["size"]) for i in images)))


if __name__ == "__main__":
    main()
