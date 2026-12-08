#!/bin/sh
# Build the demo page into docs/ and remove built files no longer referenced.
set -e
cd "$(dirname "$0")/../web" && npx vite build >/dev/null
cd ../docs
# main files first (an old main can reference an old chunk), then the chunks the remaining main references
for pass in 1 2; do
  for f in assets/*; do
    b=$(basename "$f")
    if ! grep -q "$b" index.html && ! cat assets/main-*.js | grep -q "$b"; then rm -f "$f"; fi
  done
done
ls assets
