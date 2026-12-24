# 20. Overlapping windows fold separately, and silence is a value

Status: accepted. Blood 0.0.22. Extends ADR 4 and ADR 13.

## Overlapping windows

"The average of the last 5 minutes, once a minute" needs windows that overlap. The options:

- **Keep the items of the last `width`.** The number of items has no bound that the caller chose, unless a second limit is added.
- **Fold small windows and combine their results.** This is the least work, but `Fold` has no way to combine two results, and an average has none.
- **One fold for each open window.** Chosen. `width` and `every` set the bound, and any `Fold` works.

`hopping_fold(source, width, every, f)` starts a window at every multiple of `every`. The cost is `width / every` folds for each item, so a long window with a small hop is slow.

The windows still open at the end come out too, as in `tumbling_fold`. They are short, and nothing marks them.

## Silence

A sensor that stops sending gives nothing to look at, so no operator could report it. `quiet(source, limit)` gives a value for each time that nothing came for `limit`, by the gap rule of `sessions` and `debounce`.

A caller wants to know about silence while it lasts, and also when it ended. So `quiet_live` gives the same quiet time twice: first with an `until` of `.None`, then with its end. One type for both keeps it to one output per item, so `Quiet` has the usual `offer` and `advance`.

## Consequences

- `quiet` discards the items. To use them as well, split the stream with `send_each`.
- It reports nothing before the first item: a sensor that never sent anything looks like one that does not exist.
- `quiet` watches the whole stream. For one sensor of many, give each its own channel. A version by key is not there yet.
