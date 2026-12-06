#!/usr/bin/env bash
# Build one installer exe (Nuitka, Windows py): the Korean patch or the hybrid tech mod.
#   scripts/build.sh                      # first: writes build/stage and build/hybrid
#   scripts/build_installer.sh [ko|hybrid]   (default ko)   -> dist/<name>.exe  |  dist/hybrid/<name>.exe
# The two installers are independent (disjoint files, separate backup folders kor_bak / hybrid_bak).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TOOLS="$ROOT/../../tools-l10n-ko/tools/build/installer"
VARIANT="${1:-ko}"
PRISTINE="${PRISTINE:-$ROOT/source/game}"
case "$VARIANT" in
  ko)     CFG="$ROOT/installer/config.template.json";        PATCHED="$ROOT/build/stage";  README="$ROOT/installer/README.md";        DIST="$ROOT/dist" ;;
  hybrid) CFG="$ROOT/installer/hybrid/config.template.json"; PATCHED="$ROOT/build/hybrid"; README="$ROOT/installer/hybrid/README.md"; DIST="$ROOT/dist/hybrid" ;;
  *) echo "usage: $0 [ko|hybrid]" >&2; exit 2 ;;
esac
[ -d "$PATCHED" ] || { echo "$PATCHED missing: run scripts/build.sh first" >&2; exit 1; }
WORK="$ROOT/build/installer/$VARIANT"
rm -rf "$WORK"; mkdir -p "$WORK/payload" "$DIST"
python3 "$ROOT/scripts/make_installer_config.py" "$CFG" "$PATCHED" "$PRISTINE"
NAME="$(python3 "$TOOLS/exe_name.py" "$CFG" "$ROOT")"   # {exe_name}_{version}_{yymmdd}_{commit}[-dirty]
# the name carries the commit: a regenerated file list must be committed first
case "$NAME" in *-dirty) echo "uncommitted changes (the refreshed files list?): commit, then rerun" >&2; exit 1 ;; esac
python3 "$TOOLS/make_payload.py" --template "$CFG" --out "$WORK/payload" \
  --patched-dir "$PATCHED" --pristine-dir "$PRISTINE"
rm -f "$DIST"/*.exe || { echo "cannot remove dist exe: close the running installer" >&2; exit 1; }
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$(wslpath -w "$TOOLS/build.ps1")" \
  -Name "$NAME" -Payload "$(wslpath -w "$WORK/payload")" \
  -Config "$(wslpath -w "$WORK/payload/config.json")" -Out "$(wslpath -w "$DIST")"
if [ -f "$(dirname "$CFG")/fonts.json" ]; then   # font licences + the generated "사용 폰트" section
  python3 "$TOOLS/ship_fonts.py" --fonts "$(dirname "$CFG")/fonts.json" --repo "$ROOT" \
    --readme "$README" --dist "$DIST" --out-readme "$WORK/README.merged.md"
else
  cp "$README" "$WORK/README.merged.md"
fi
bash "$TOOLS/ship_readme.sh" "$WORK/README.merged.md" "$DIST/README.md"
[ "$DIST/$NAME.exe" -nt "$TOOLS/installer.py" ] || { echo "$DIST/$NAME.exe is older than installer.py (build failed?)" >&2; exit 1; }
echo "built: $DIST/$NAME.exe"
