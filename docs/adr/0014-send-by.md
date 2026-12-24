# 14. Routing by key stops when a consumer leaves

Status: accepted. Blood 0.0.22.

## Problem

`send_each` gives every item to everyone. Sharing the work out, with the items of one sensor still in order, was not possible.

## Decision

`send_by(source, sinks, f)` sends each item to sink number `key % sinks.len()`. The key comes from a struct that implements `Route`, for the reason in ADR 1. The same key always goes to the same sink, so its items stay in order.

When a consumer has closed its channel, `send_by` stops at the first item meant for it and gives that item back. The alternatives were:

- **Discard the items for that consumer.** This loses data without saying so.
- **Send them to another consumer.** Then the items of one key are in two places, and their order is lost.

This differs from `send_each`, which goes on: there the other consumers still get every item.

## Consequences

- One full channel holds up all the consumers. A key that is much more common than the others limits the speed of the whole.
- `split_model_tests.blood` models `send_each` and `send_by` with two channels, two consumers, 4 items and bounds 1 and 2. It proves that nothing is lost, duplicated or out of order, and that there is no deadlock, even if a consumer leaves. It also covers the gap that ADR 10 left.
- The model catches the mistake the docs warn of, one thread that reads the channels in turn, as a deadlock. Nothing catches it in a real program.
- Like the model in ADR 3, it describes the design. The threaded tests check the code.
