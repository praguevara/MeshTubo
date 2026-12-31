#!/bin/sh
set -eu
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/zephyr/drivers"
touch "$work/zephyr/init.h" "$work/zephyr/kernel.h"
for h in i2c adc gpio; do touch "$work/zephyr/drivers/$h.h"; done
cc --version | head -1
for ma in 100 80; do
opts="-O2 -It20_b3 -DT20_CHARGE_MA=$ma -fsanitize=undefined -fno-sanitize-recover=all"
cc -std=c11 -Wall -Wextra -Werror $opts tests/core.c -o "$work/core"
"$work/core"
cc -std=c11 $opts -I"$work" -DMULT=10800 -c tests/bridge.c -o "$work/bridge.o"
python3 tests/radio.py "$work/radio.inc"
for adapter in ZephCore ZephtaCore; do
 echo "Testing $adapter C++ excerpts against board_init.c and mock Zephyr calls"
 c++ -std=c++17 $opts -I"$work" -Itests/"$adapter" tests/test.cpp "$work/bridge.o" -o "$work/run"
 "$work/run"
done
done
cc -std=c11 -O2 -Wall -Wextra -Werror -fsanitize=undefined -fno-sanitize-recover=all -It20_b3 -DMT1_HOST_TEST tests/winter.c -o "$work/winter"
"$work/winter"
