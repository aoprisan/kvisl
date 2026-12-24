# 21. What to forget when there are too many keys

Status: accepted. Blood 0.0.22. Extends ADR 19 and ADR 20.

## Problem

In a stream that mixes sensors, `dedup` finds no repeats, because the item before is from another sensor and each reading has its own time. `quiet` finds no silence, because one busy sensor covers for a dead one.

## Decision

`changes_by` compares the value of an item with the last value of the same key. `quiet_by` watches each key on its own. Both take the key from `Route` and hold at most `max_keys` keys.

`tumbling_fold_by` can give out partial results when it is full (ADR 19). These two cannot: they have to forget a key. Both forget the one that has been silent for longest, but the effect differs:

- **`changes_by`** keeps the next item of a forgotten key, even if nothing changed. An extra item is harmless. A lost change is not.
- **`quiet_by`** can no longer report on that key. That is a loss, so it must show: `forgotten` counts how often it happened.

The other choice for `quiet_by` was to refuse new keys when full. Then old, dead keys would keep their places for good, and new sensors would never be watched.

## Consequences

- The items of the other keys move the time forward, so `quiet_by` can report a silence while it lasts without a live source. If all keys stop at once, only `quiet_by_live` reports it.
- One item can make several keys known as silent, so `quiet_by` has only the source form, as `flatten` does (ADR 6).
- Late items follow ADR 2, with one clock for all keys. A sensor whose clock is behind the others counts as having sent at their time.
