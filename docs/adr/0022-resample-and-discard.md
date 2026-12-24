# 22. Repeating old values, and discarding new ones

Status: accepted. Blood 0.0.22.

## Even times

Sensors report at odd times, but a chart or a comparison needs a value for every minute. `resample(source, every)` gives the newest value at each multiple of `every`.

If nothing came, the value is repeated. The alternatives were:

- **Give nothing for that time.** Then the grid has holes, and filling them is the caller's work again.
- **Interpolate.** This needs arithmetic on `T` and the next item, and it makes up values that no sensor measured.

One item can release any number of values. Because the consumer pulls, they are made one at a time and nothing has to be stored. A push library would need a buffer or a limit here.

## A producer that cannot wait

`send_all`, `send_each` and `send_by` hold the producer back. A sensor cannot be held back: if its thread waits, readings are lost somewhere else, where nobody counts them. `send_or_discard` uses `try_send`, discards the item if the channel is full, and counts it. The name says what it does, as the rules in `CLAUDE.md` ask.

It discards the newest item. Discarding the oldest would suit a display better, but the producer would have to take items out of the channel while the consumer reads from it, and could then no longer say which side lost what.

## Consequences

- `resample` hides a sensor that has stopped. Its docs point to `quiet`.
- Under load the consumer of `send_or_discard` sees old items first. A small bound limits how old.
- There is no `verify` model for `send_or_discard`. It never waits, so it cannot deadlock, and threaded tests check that every item is counted once.
- `resample` holds plain values, so over a channel other operators can be wrapped around it, unless the values own text or a list (ADR 17).
