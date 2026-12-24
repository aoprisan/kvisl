# 9. The caller may say what time it is

Status: accepted. Extends ADR 2. Extended by ADR 13.

## Problem

Operators learn the time only from items. When a live source goes quiet, a settled `debounce` or a finished window stays inside until the next item, which may be hours away.

## Options

- **Let the operator read a clock.** Tests would have to sleep, and recorded data could not be replayed.
- **Put ticks in the stream, beside the items.** Every operator would have to pass on ticks it does not care about.
- **An `advance(now)` call on the operator.** Chosen.

## Decision

`Debounce`, `Sample`, `Tumbling` and `TumblingFold` have `advance(now)`. It gives what `now` shows to be finished, or `.None`. `Throttle` has none, because it holds nothing back. The caller waits with `Channel.recv_timeout` and calls `advance` when the wait runs out.

## Consequences

- `now` must be in the same unit and on the same clock as `at`.
- `advance` counts as time seen. An item that arrives with an earlier `at` is then late, and ADR 2 applies. A caller whose items take a while to arrive should pass a `now` that lags by that much.
- If `now` never passes the next item's time, the results are the same as without it, only earlier. A property test checks this for all four.
- It is on the plain operators only. A chain of sources has nobody to call it, so a live pipeline has to run its time operator by hand at the edge. ADR 13 lifts this for the first operator after a channel.
