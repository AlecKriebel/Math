#!/bin/sh
# Build main.pdf with Tectonic; fail on overfull boxes and undefined references.
set -eu
cd -- "$(dirname -- "$0")"
TECTONIC=${TECTONIC:-$(command -v tectonic || echo "$HOME/.local/bin/tectonic")}
work=$(mktemp -d "${TMPDIR:-/tmp}/antiinv.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
"$TECTONIC" --keep-logs --outdir "$work" main.tex
if grep -Ei 'overfull|undefined (citation|reference|control)|multiply defined' "$work/main.log"; then
    echo 'TeX problems listed above.' >&2
    exit 1
fi
mv "$work/main.pdf" main.pdf
echo 'Built main.pdf without warnings.'
