# 10. A stream splits at the edge, at the pace of the slowest consumer

Status: accepted. Blood 0.0.22.

## Problem

Streams could be joined but not split. A pulled source has one consumer: if two pull from it, each gets a part of the items.

## Options

- **Two sources that share a buffer.** One can run ahead of the other, so the buffer has no bound unless one of them blocks, and both are often on the same thread.
- **Drop items for a consumer that falls behind.** This keeps the others fast, but discards items by timing.
- **One producer that sends a copy to each channel and waits for all.** Chosen.

## Decision

`send_each(source, sinks)` pulls an item, sends a copy to every open sink in order, and only then pulls the next. A consumer that closes its channel is left out from then on. When an item reaches no one, `send_each` stops and gives it back as `unsent`.

## Consequences

- The slowest consumer holds up the others. A larger bound on its channel only absorbs short delays.
- A consumer that leaves misses the rest. `counts` says how many items its channel took.
- Every item is cloned once per open sink.
- One thread that reads the channels one after the other can wait forever. The docs say so; nothing checks it.
- The `verify` model of ADR 3 covers one channel. This has threaded tests, but no model of its own.
- `Sink` is linear, so the list is built with `Vec.new_linear` and `push_linear`.
