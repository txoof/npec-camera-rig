# Project board

Field and option ids for `txoof/npec-camera-rig` board 5 (`PVT_kwHOANmg6c4BmGmA`), and the
commands referenced from CLAUDE.md's *Parallel work*.

Every card lookup goes through `docs/agents/board-items.sh`, not a direct `gh project item-list`
call. It makes one `gh` call (`gh` itself pages through the results), with a limit well above the
board's current size, and fails loudly instead of silently missing cards past the limit, which is
what the old hardcoded `--limit 500` did (#626). It needs `jq` on the machine running it. Run it
with the repo root resolved, since agent shells change directory between commands.

## Listing the current round's Todo cards

```bash
"$(git rev-parse --show-toplevel)/docs/agents/board-items.sh" -r \
  '.items[] | select(.round != null and .status == "Todo")
    | select((.round.startDate | strptime("%Y-%m-%d") | mktime) as $s
        | now >= $s and now < $s + .round.duration * 86400)
    | [.round.title, .priority, .content.number, .title] | @tsv'
gh api repos/txoof/npec-camera-rig/milestones --jq '.[] | "\(.title)\n\(.description)\n"'
```

## Adding or moving a card

The board may already hold the card (it can add new issues on its own), and `item-add` then fails
with "Content already exists". Look the card up first and add it only when it is missing. Stop if
the lookup itself fails, do not fall through to `item-add` for a card that may already be there:

```bash
url=<issue-or-PR-URL>
board="$(git rev-parse --show-toplevel)/docs/agents/board-items.sh"
item=$("$board" -r ".items[] | select(.content.url==\"$url\") | .id") \
  || { echo "board lookup failed, not falling back to item-add" >&2; exit 1; }
[ -n "$item" ] || item=$(gh project item-add 5 --owner txoof --url "$url" --format json --jq .id)
gh project item-edit --project-id PVT_kwHOANmg6c4BmGmA --id "$item" \
  --field-id PVTSSF_lAHOANmg6c4BmGmAzhkw6FQ --single-select-option-id <column-id>
```

Column ids: Todo `2ddd622b`, In Progress `3d30af1f`, In Review `822c51c8`, Done `d284367f`.

Priority: field id `PVTSSF_lAHOANmg6c4BmGmAzhk3jzA`, option ids High `dc5dda64`, Medium `80dc29a9`,
Low `feb93a98`. Set it with the same `item-edit` command.

Round: field id `PVTIF_lAHOANmg6c4BmGmAzhl5GEo`, iteration ids Round 1 (15 to 22 Oct) `5fb3e246`,
Round 2 (23 Oct to 5 Nov) `6f459427`, Round 3 (6 to 19 Nov) `62ef7908`, Round 4 (20 Nov to 3 Dec)
`bc9ee329`, Round 5 (4 to 24 Dec) `bca6f5ab`. Set it with `item-edit` and `--iteration-id <id>` in
place of `--single-select-option-id`.
