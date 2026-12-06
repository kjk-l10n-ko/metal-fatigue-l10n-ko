#!/usr/bin/env bash
# Build the Korean patch + unlock_parts mod and assemble the play-test copy.
#   scripts/build.sh            -> build/stage, build/unlock_parts, build/testgame
# build/testgame = source/game + stage + unlock_parts (Save/ is kept across rebuilds).
set -euo pipefail
R=$(cd "$(dirname "$0")/.." && pwd)
T=$(cd "$R/../../tools-l10n-ko" && pwd)
SRC=$R/source/game STAGE=$R/build/stage UNL=$R/build/unlock_parts GAME=$R/build/testgame

rm -rf "$STAGE" "$UNL"
PYTHONPATH=$T python3 -m adapters.metal_fatigue apply \
  --po "$R/locales/game_ko_approved.po" --src "$SRC" --dst "$STAGE"
python3 "$R/scripts/build_font.py" --src "$SRC" --out "$STAGE"
# the adapter may have written exe string patches; code patches go on top of them
EXE_SRC=$SRC; [[ -f $STAGE/MFatigue.exe ]] && EXE_SRC=$STAGE
python3 "$R/scripts/patch_exe.py" --src "$EXE_SRC" --out "$STAGE"
python3 "$R/scripts/verify_patch.py" --stage "$STAGE" --src "$SRC"
python3 "$R/scripts/test_wrap.py" --stage "$STAGE" --src "$SRC"
python3 "$R/scripts/build_unlock_parts.py" --src "$SRC" --out "$UNL"
python3 "$R/scripts/build_unlock_parts.py" --check "$UNL"

# a running game locks the exe/dll mid-sync and would be left with original TBDs
if tasklist.exe /FI "IMAGENAME eq MFatigue.exe" 2>/dev/null | grep -qi mfatigue; then
  echo "MFatigue.exe is running: close the game, then rerun to update build/testgame" >&2
  exit 1
fi

rsync -a --delete --exclude /Save/ "$SRC/" "$GAME/"
rsync -a --exclude font_layout.json "$STAGE/" "$GAME/"
rsync -a --exclude .unlock_parts-manifest.json "$UNL/" "$GAME/"
echo "testgame ready: $(wslpath -w "$GAME/MFatigue.exe")"
