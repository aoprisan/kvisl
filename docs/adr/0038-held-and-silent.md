# 38. `reorder` and `quiet_by` take the same time however much they hold

Status: accepted. Changes one consequence each of ADR 16 and ADR 29.

## Problem

`reorder` kept its items in one list and took the earliest from the front, which moves all the others. `quiet_by` looked for the next key to report from the one that was silent for longest, past all that it had reported.

## Decision

- **`reorder`** holds two lists. `held` has the newer items in time order, and `early` the older ones with the earliest last. The earliest comes off the end of `early`. When that is empty, `held` is turned round and takes its place. So each item moves once.
- **`quiet_by`** remembers the first key that it has not reported. The ones before it have been silent for longer, so all of them have been.

## Consequences

| ns per item | before | after |
|---|---:|---:|
| `reorder`, 10 held | 16 to 22 | 13 to 15 |
| `reorder`, 10 000 held | 38 000 to 44 000 | 11 to 20 |
| `quiet_by`, 10 silent keys | 16 to 18 | 6 to 11 |
| `quiet_by`, 10 000 silent keys | 24 000 to 27 000 | 16 to 27 |

Three runs on a shared cloud machine, with items in time order.

- A late item still costs a step for each one that it has to pass, and moves others. Most items are not late.
- What comes out is as before: the property tests against the list versions did not change.
