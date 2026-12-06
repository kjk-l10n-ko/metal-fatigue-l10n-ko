#!/usr/bin/env python3
"""Refresh files[] of an installer config from the built tree.

  make_installer_config.py <config.template.json> <patched dir> <pristine dir>

Every file under <patched dir> (except build metadata) becomes a gated zstd_delta entry
against the pristine game file: game data is never shipped whole.
"""
import json
import os
import sys

SKIP = {"font_layout.json", ".unlock_parts-manifest.json"}


def main(cfg_path, patched, pristine):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    files = []
    for d, _, fs in os.walk(patched):
        for f in fs:
            if f in SKIP:
                continue
            rel = os.path.relpath(os.path.join(d, f), patched).replace(os.sep, "/")
            if not os.path.isfile(os.path.join(pristine, rel)):
                sys.exit("no pristine counterpart for %s (a delta needs the original)" % rel)
            files.append({"path": rel, "mode": "zstd_delta", "gate": True})
    cfg["files"] = sorted(files, key=lambda e: e["path"])
    with open(cfg_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("%s: %d files" % (cfg_path, len(files)))


if __name__ == "__main__":
    main(*sys.argv[1:4])
