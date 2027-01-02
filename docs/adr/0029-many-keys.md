# 29. Many keys

Status: accepted. Blood 0.0.22. Extends ADR 19 and ADR 21.

## Problem

The operators with keys compared each item with every key they held. That is fine for ten sensors. With 1000, `changes_by` took over 5000 ns per item, and `tumbling_fold_by` about 150 ns.

And a `Step` sees all keys mixed. A running total for each sensor needed a struct that keeps its own table.

## Decision

`changes_by`, `quiet_by` and the new `scan_by` share one memory, `Recent`: a map from key to place, and links between the places in the order the keys were last seen. Finding a key, moving it to the end and forgetting the oldest each take the same time, however many there are. What gets forgotten is as before.

`tumbling_fold_by` forgets nothing, so it needs no order. It uses a map only from 17 keys on. With fewer it is faster to look at each.

`scan_by(source, max_keys, route, step)` gives each key a clone of `step`. Like `quiet_by` it loses something when it forgets a key, since that key starts afresh. So it counts them in `forgotten`.

## Consequences

| ns per item | 8 keys, before | after | 1000 keys, before | after |
|---|---:|---:|---:|---:|
| `changes_by` | 43 | 7 to 9 | 5300 to 7200 | 7 to 8 |
| `tumbling_fold_by` | 5 to 8 | 7 | 143 to 172 | 7 to 16 |

- With room for 900 of 1000 keys in turn, so that every item makes it forget one, `changes_by` takes 31 ns.
- `quiet_by` still walked past the keys that it had reported as silent and that never came back. ADR 38 changes that.
- `Recent` is checked against a plain list with a property test, and each operator against its list version.
