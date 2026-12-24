# 24. The two ends of a stream

Status: accepted. Blood 0.0.22. Extends ADR 23.

## Decision

- `take_last(source, n)` has only the source form. Its results come out after the end, `n` of them, and `finish` gives at most one.
- `skip_last(source, n)` holds `n` items and gives each one when `n` more have come. So it works for an endless source, and `take_last` does not.
- `default_if_empty(source, value)` gives `value` if nothing reached it.
- `take_before(source, at)` and `skip_before(source, at)` are `take_while` and `skip_while` with a fixed condition, not new operators. They compare the time of each item with `at`.

Rx has `takeUntil` with a second stream as the signal. Here the caller gives a time. A signal from a stream would mean asking two sources which one is first, and a pulled source cannot say that without waiting.

`take_before_live` also ends when the clock passes `at` and no item comes. That is the way to stop reading a quiet channel on time.

## Names

The plan was one struct `Before`, used as `take_while(source, Before { at })`. Blood refuses that twice: one type cannot implement `Keep` for both `Stamped` and `Live` items (finding 11), and `T` may not appear in the trait's argument alone (finding 12). With `T` in the struct, callers would have to write it out. The functions take it from the source.

## Consequences

- Late items follow the rule of `take_while` and `skip_while`: only the first item that is not earlier counts. An earlier item after it does not end or restart anything.
- `take_before_live` ends its stream, but does not close the channel. A producer that goes on sending will wait once the channel is full, so close the channel when you are done.
