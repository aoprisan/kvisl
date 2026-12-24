# 19. Windows by key keep one fold per key, up to a bound

Status: accepted. Blood 0.0.22. Extends ADR 4.

## Problem

`tumbling_fold` gives one result per window for the whole stream. With several sensors in one stream, "the average per sensor per minute" needed one channel and one pipeline for each, through `send_by`.

## Decision

`tumbling_fold_by(source, width, max_keys, route, f)` keeps one fold for each key that the open window has seen. The key comes from `Route`, as for `send_by`, and each key starts with a clone of `f`.

The number of keys depends on the data, so it needs a bound (the rule in `CLAUDE.md`). When a window has more keys than `max_keys`, all results so far come out marked `more`, and the keys start again. The alternatives were:

- **Ignore new keys.** This loses items.
- **Give out only the oldest key.** Less comes out early, but then each result needs its own `more`, and it is harder to say what a partial result means.

All keys share one clock. With a clock for each key, a window could stay open until the end for a key that went quiet.

`distinct(source, n)` has a bound for the same reason. It remembers the last `n` items it kept, so it is not a promise that nothing repeats, and its docs say so.

## Consequences

- A partial result is only useful if the caller can combine it with the next one. A sum can be added up. An average cannot: use a sum and a count, or a large enough `max_keys`.
- Each item is compared with every open key, and in `distinct` with every item remembered. This suits tens of keys. We have not measured where a map would be faster.
- One item can release many results, so there is no `offer` form, as for `flatten` (ADR 6).
- The source holds lists, so over a channel no operator can be wrapped around it (ADR 17).
