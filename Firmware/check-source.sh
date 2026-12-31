#!/bin/sh
# Verify one clean tree matching Pins.csv. Work on a private temporary copy.
set -eu
fw=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
source_tree=$(CDPATH= cd -- "$1" && pwd)
test -d "$source_tree/zephcore"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp -R "$source_tree/zephcore" "$work/"
cd "$work"
test ! -e zephcore/boards/nrf54l/t20_b3
cp -R "$fw/t20_b3" zephcore/boards/nrf54l/
git apply --check "$fw/telemetry.patch" "$fw/tx-guard.patch"
git apply "$fw/telemetry.patch" "$fw/tx-guard.patch"
python3 zephcore/scripts/board_manifest.py check
grep -q 't20_guard_linked' zephcore/adapters/radio/LoRaRadio.cpp
grep -q 't20_wake_radio' zephcore/src/server_main_common.cpp
grep -q 't20_read_snapshot' zephcore/adapters/sensors/ZephyrSensorManager.cpp
echo "PASS patch application and source manifest, $(basename "$source_tree")."
