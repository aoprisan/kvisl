# 23. Four gaps next to Rx, filled in a pull design

Status: accepted. Blood 0.0.22. Extends ADR 11, ADR 14 and ADR 18.

## One result for a whole stream

`fold(source, f)` reuses `Fold`, so the same struct works for a stream and for a window. An empty stream gives `.None`, because `Fold.finish` is only defined after an item.

## `combine_latest`

ADR 11 chose `with_latest`, with one output per left item. Some uses, such as a display of two sensors, want a pair whenever either side changes. `combine_latest` goes by the time of the items, not by their arrival, so the result is the same on every run. The price is that a quiet input holds up the other.

## `recover`

Rx has `retry` and `catchError`. Both ask what to do after an error, so one trait, `Recover`, answers it. It gets the error and the number of values given so far. An Rx retry starts again and repeats values; with the number, a source can go on where it stopped. The operator has no limit on tries, and its docs say so: the limit is a field in the caller's struct.

## Merging in order of arrival

`merge` takes turns, because a pulled source cannot be asked whether it is ready. The thing that can wait for several producers at once is a channel. So this needs no new operator: every producer runs `send_all` into the same channel.

A channel closes when its last sink goes. If a fast producer ends before a slow one has made its sink, the slow one finds the channel closed. So the caller keeps one sink as a guard, and releases it when all producers are done. A sink cannot be made first and moved into a `fork` (Blood refuses that), so the guard is the way that has no race.

This is also the safe way to bring the channels of one `send_by` together again: a worker for each channel, all sending into one. Merging those channels directly can lock up (ADR 15).

## Consequences

- The order between producers differs from run to run. Items of one producer stay in order.
- `recover` cannot go on with a source that reads from a channel, because `Recover` must own what it gives.
- There is no `verify` model for several producers. Threaded tests cover it, with a guard and without.
