#!/usr/bin/env bash
# One gh project item-list call for every project-board card lookup (#626).
#
# Fetches every card in one GraphQL-backed call, with a limit well above the
# current board size, and fails loudly if the result count reaches that
# limit: that would mean the board has grown past what this script can see,
# the same silent failure #626 found at the old --limit 500.
#
# Usage: board-items.sh [jq-args...]
#   board-items.sh                       # raw item-list JSON on stdout
#   board-items.sh -r '.items[] | .id'   # extra args are passed straight to jq
set -euo pipefail

limit=2000

items=$(gh project item-list 5 --owner txoof --limit "$limit" --format json)
count=$(printf '%s' "$items" | jq '.items | length')

if [ "$count" -ge "$limit" ]; then
  echo "error: gh project item-list returned $count items, at or above the limit" \
    "of $limit cards. The board may hold cards this script cannot see; raise" \
    "'limit' in $0 and retry." >&2
  exit 1
fi

if [ "$#" -gt 0 ]; then
  printf '%s' "$items" | jq "$@"
else
  printf '%s' "$items"
fi
