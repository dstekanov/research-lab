#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
here=$(CDPATH= cd "$(dirname "$0")" && pwd)
source_dir=${1:?Pass the directory containing article.pdf and source.zip}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "$source_dir/article.pdf" "$source_dir/source.zip" "$here/SOURCE-MANIFEST.json" "$tmp/"
python3 "$here/measure.py" "$tmp" > "$tmp/results.json"
python3 "$here/audit.py" "$tmp" > "$tmp/audit.json"
python3 "$here/secondary.py" > "$tmp/secondary.json"
python3 "$here/compare.py" "$tmp"
for name in results audit secondary; do cmp "$tmp/$name.json" "$here/$name.json"; done
