#!/bin/sh
# Rebuilds everything in assets/ except the site screenshots.
# Needs: python3 with fonttools and brotli, node with playwright-core and its Chromium, and libwebp.
set -e
cd "$(dirname "$0")"
for n in header tributary linkbraid; do
  python3 $n.py ../assets/$n.svg
  python3 $n.py ../assets/$n-still.svg static
done
cd atelier
node atelier.mjs
img2webp -loop 0 -lossy -q 74 -m 4 $(tr '\n' ' ' < frames/args.txt) -o ../../assets/atelier.webp
cwebp -quiet -q 84 frames/000.png -o ../../assets/atelier-still.webp
rm -r frames
