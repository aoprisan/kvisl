# 28. Slow work on several threads

Status: accepted. Blood 0.0.22.

## Problem

`scan` runs one item at a time. If the work is slow, such as a request or heavy arithmetic, several threads should share it. The results should still come in the order of the items, and memory should stay bounded even if one item takes far longer than the rest.

## Decision

`parallel(ahead)` is a value with three sides: `feed` pulls the source, `work` runs a function, and `results` is a source. The caller forks a task for `feed` and one for each worker. So the library starts no threads and needs no capability, as with the other edges.

- **Order.** Item `n` leaves its result in slot `n % ahead`, a channel of capacity 1. The consumer reads the slots in turn.
- **Bound.** `feed` needs a ticket for each item, and the consumer gives it back once it has the result. So at most `ahead` items are on their way, and a slot is always empty when its next result comes.
- **Leaving early.** The consumer calls `stop`, which closes every channel, so nobody waits.
- **Errors.** The function gives a `Result`, and `until_error` goes after `results`.

The function is a closure, and not a `Step`: it is only passed down, never stored, and runs on several threads, so it cannot keep state of its own.

## Rejected

- **A sequence number and a buffer that sorts.** Without tickets the buffer has no bound. With them it does the same as the slots, with more code.
- **An unordered variant.** Workers that read one shared channel and `send_all` into another already do that. The README shows how, and a test covers it.

## Consequences

- One slow item holds up the results behind it, and after `ahead` items the source too.
- Handing an item over and back cost about 1 to 2 µs in our measurement. For work that takes less than a few microseconds it is slower than a loop. Send batches then.
- Without a worker, or if the consumer leaves without `stop`, the others wait forever. The compiler cannot catch this.
- `parallel_tests.blood` has a `verify` model with two workers and four planted mistakes, and tests on threads.
