# 4. A window can fold its items instead of storing them

Status: accepted. Blood 0.0.22.

## Problem

`tumbling` stores each window. For an average or a maximum the items are thrown away at once, and storing them made the averaging benchmark cost about twice a hand-written loop. Its `max` bound also splits a big window, so a careless average of a part looks like the average of the window.

## Options

- **`scan` over the items.** A `Step` gives one output per item, so it cannot answer once per window.
- **Pass a closure to a function that drains the source.** It works, but the result is not a source and does not chain.
- **A second trait, `Fold`, with `add` and `finish`.** Chosen.

## Decision

`tumbling_fold(source, width, f)` calls `f.add` for each item and `f.finish` when a later window starts or the input ends. `finish` also clears the state. The result is `Stamped` with the window's start. Windows and late items follow ADR 2, exactly as in `tumbling`.

## Consequences

- It holds no items, so there is no bound to choose and no window in parts.
- A `finish` that forgets to clear its state leaks one window into the next. The trait cannot check that. A fresh copy of `f` per window would avoid it, but would make every fold implement `Clone`.
- In the benchmark it runs close to the hand-written loop.
- `tumbling` stays, for when the items themselves are needed.
