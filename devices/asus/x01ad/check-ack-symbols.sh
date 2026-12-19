#!/usr/bin/env bash
set -euo pipefail

src="${1:-ack-work/common}"
if [[ ! -d "$src" ]]; then
  echo "ACK source tree not found: $src" >&2
  exit 2
fi

echo "ACK source: $src"
grep -E '^(VERSION|PATCHLEVEL|SUBLEVEL) =' "$src/Makefile" | head -n 3

symbols=(NTSYNC ZRAM ZRAM_MULTI_COMP ZRAM_DEF_COMP_LZ4 ZRAM_DEF_COMP_ZSTD PSI UCLAMP_TASK CPU_FREQ DEVFREQ)
for symbol in "${symbols[@]}"; do
  if grep -RqsE "^config ${symbol}([[:space:]]|$)" "$src" --include='Kconfig*'; then
    printf 'PRESENT  %s\n' "$symbol"
  else
    printf 'MISSING  %s\n' "$symbol"
  fi
done
