# 3. The producer's end is a sink that closes itself

Status: accepted.

## Problem

A consumer waits forever if the producer stops without closing the channel, and a producer waits forever on a full channel that nobody reads. An item can also be lost between leaving the source and entering the channel.

## Decision

- `send_all` takes a `std.sync.Sink` by `move` and always releases it. The last sink to go closes the channel, so the consumer always sees the end.
- The consumer cancels with `Channel.close`. `send_all` then gives `Stopped { count, unsent }`, so the item in hand is not lost. This is a value and not a `fails` row, because stopping early is an ordinary way for a stream to end.
- `kvisl.channel` requires a bound above 0, because `std.sync.Channel.new(0)` has none.

`model_tests.blood` explores this protocol for bounds 1 to 3 and 6 items, where either side may stop at any point. Four planted mistakes show that the checks can fail.

## Consequences

- With a bound of `n`, the source is at most `n + 1` items ahead of the consumer.
- A consumer that stops early must close the channel. Dropping a `from_channel` source does not, because the source only borrows the channel.
- With several producers, someone must hold a sink until all have started, or the first to finish closes the channel. `edges_tests.blood` shows how.
- `from_channel` gives the same `.None` for a closed channel and for a cancelled task.
- The model treats a channel operation as one step. It does not check `std.sync` itself.
