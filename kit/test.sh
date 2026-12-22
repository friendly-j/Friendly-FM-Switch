#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cc -std=c11 -Wall -Wextra -Werror -fsanitize=address,undefined kit/test.c -o "$tmp/menu"
"$tmp/menu"
bash ram/test.sh
python3 -B selftest.py
