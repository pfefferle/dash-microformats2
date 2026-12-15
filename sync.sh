#!/bin/sh
#
# Mirror the microformats2 wiki pages into cache/site.
# rebuild.py generates the docset from there.

set -eu
cd "$(dirname "$0")"

WIKI=https://microformats.org/wiki

# Always start from scratch, so that pages deleted from the wiki disappear.
rm -rf cache/site cache/hts-cache cache/hts-log.txt

httrack "$WIKI/microformats2" \
  -O cache/site,cache -I0 \
  --quiet --timeout=60 --retries=5 --sockets=4 \
  --connection-per-second=5 --max-rate=250000 \
  --keep-alive --depth=4 --mirror --robots=0 \
  --user-agent 'dash-microformats2 (httrack)' \
  "-*" "+$WIKI/h-*" "-$WIKI/h-*feedback*" "-$WIKI/h-*issues*" "-$WIKI/h-*brainstorming*" "-$WIKI/h-*draft*" "-$WIKI/h-*-to-do*" \
  "+$WIKI/microformats2-*" \
  "+$WIKI/load.php*only=styles*"

# httrack exits with 0 even if pages are missing.
if grep 'Error:' cache/hts-log.txt; then
  echo 'sync failed, see cache/hts-log.txt' >&2
  exit 1
fi
