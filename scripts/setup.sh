#!/bin/sh
# Copies Blood Native's `native` package next to this library so `blood check`,
# `blood lint` and `blood test` can build it. Blood needs path dependencies to
# live in the same checkout, and a git dependency on blood-native is refused
# because its test helpers call `std.dbg`.
#
#   scripts/setup.sh ../blood-native        # a checkout of blood-native
#   scripts/setup.sh node_modules/blood-native
set -eu

src="${1:-}"
if [ -z "$src" ]; then
    echo "usage: scripts/setup.sh <path to blood-native>" >&2
    exit 2
fi
if [ -d "$src/blood/native" ]; then
    from="$src/blood/native"
elif [ -d "$src/native" ]; then
    from="$src"
else
    echo "no blood/native folder in $src" >&2
    exit 1
fi

root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
rm -rf "$root/native"
mkdir -p "$root/native"
for f in "$from"/*.blood "$from"/package.blood; do
    case "$f" in
        *_tests.blood) ;;
        *) cp "$f" "$root/native/" ;;
    esac
done
echo "copied $(ls "$root/native" | wc -l | tr -d ' ') files to native/"
