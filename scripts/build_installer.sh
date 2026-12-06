#!/usr/bin/env bash
# Build one installer exe (Nuitka, Windows py).
#   scripts/build.sh                                   # first: writes build/stage and build/unlock_parts
#   scripts/build_installer.sh [ko|unlock_parts|both]  # default ko
#     ko            installer/                dist/<name>.exe  backup kor_bak
#     unlock_parts  installer/unlock_parts/   dist/<name>.exe  backup unlock_parts_bak
#     both          installer/both/           dist/<name>.exe  backup kor_unlock_bak
# ko and unlock_parts touch disjoint files, so they can be installed together; `both` is the two in one exe.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TOOLS="$ROOT/../../tools-l10n-ko/tools/build/installer"
VARIANT="${1:-ko}"
PRISTINE="${PRISTINE:-$ROOT/source/game}"
WORK="$ROOT/build/installer/$VARIANT"
FONTS=""
DIST="$ROOT/dist"
case "$VARIANT" in
  ko)           CFG="$ROOT/installer/config.template.json";              PATCHED="$ROOT/build/stage";        README="$ROOT/installer/README.md";              PREFIX="MetalFatigue-Korean";             FONTS="$ROOT/installer/fonts.json" ;;
  unlock_parts) CFG="$ROOT/installer/unlock_parts/config.template.json"; PATCHED="$ROOT/build/unlock_parts"; README="$ROOT/installer/unlock_parts/README.md"; PREFIX="MetalFatigue-UnlockParts" ;;
  both)         CFG="$ROOT/installer/both/config.template.json";         PATCHED="$WORK/patched";            README="$ROOT/installer/both/README.md";         PREFIX="MetalFatigue-Korean-UnlockParts"; FONTS="$ROOT/installer/fonts.json" ;;
  *) echo "usage: $0 [ko|unlock_parts|both]" >&2; exit 2 ;;
esac
for d in "$ROOT/build/stage" "$ROOT/build/unlock_parts"; do
  [ -d "$d" ] || { echo "$d missing: run scripts/build.sh first" >&2; exit 1; }
done
rm -rf "$WORK"; mkdir -p "$WORK/payload" "$DIST"
if [ "$VARIANT" = both ]; then   # the two disjoint trees side by side (build/ is never wiped)
  mkdir -p "$PATCHED"
  rsync -a --exclude font_layout.json "$ROOT/build/stage/" "$PATCHED/"
  rsync -a --exclude .unlock_parts-manifest.json "$ROOT/build/unlock_parts/" "$PATCHED/"
fi
python3 "$ROOT/scripts/make_installer_config.py" "$CFG" "$PATCHED" "$PRISTINE"
NAME="$(python3 "$TOOLS/exe_name.py" "$CFG" "$ROOT")"   # {exe_name}_{version}_{yymmdd}_{commit}[-dirty]
# the name carries the commit: a regenerated file list must be committed first
case "$NAME" in *-dirty) echo "uncommitted changes (the refreshed files list?): commit, then rerun" >&2; exit 1 ;; esac
python3 "$TOOLS/make_payload.py" --template "$CFG" --out "$WORK/payload" \
  --patched-dir "$PATCHED" --pristine-dir "$PRISTINE"
rm -f "$DIST/${PREFIX}_"*.exe || { echo "cannot remove dist exe: close the running installer" >&2; exit 1; }
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$(wslpath -w "$TOOLS/build.ps1")" \
  -Name "$NAME" -Payload "$(wslpath -w "$WORK/payload")" \
  -Config "$(wslpath -w "$WORK/payload/config.json")" -Out "$(wslpath -w "$DIST")"
if [ -n "$FONTS" ]; then   # font licences + the generated "사용 폰트" section
  python3 "$TOOLS/ship_fonts.py" --fonts "$FONTS" --repo "$ROOT" \
    --readme "$README" --dist "$DIST" --out-readme "$WORK/README.merged.md"
else
  cp "$README" "$WORK/README.merged.md"
fi
bash "$TOOLS/ship_readme.sh" "$WORK/README.merged.md" "$DIST/README.md"
[ "$DIST/$NAME.exe" -nt "$TOOLS/installer.py" ] || { echo "$DIST/$NAME.exe is older than installer.py (build failed?)" >&2; exit 1; }
echo "built: $DIST/$NAME.exe"
