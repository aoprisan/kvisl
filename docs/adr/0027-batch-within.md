# 27. Batches by number or age

Status: accepted. Blood 0.0.22. Extends ADR 13.

## Problem

Sending items between threads in batches costs less than one by one, but `batch` holds a slow stream's items back until there are enough. `tumbling` with a `max` comes close, but its windows start at fixed times, so a batch may end just after it began.

## Decision

`batch_within(source, size, wait)` starts the clock at the first item of each batch. The batch comes out when it has `size` items or is `wait` old. `batch_within_live` does the same on a channel that may go quiet.

The items keep their time, so `flatten` on the other side gives back the same stamped stream.

`size` is at least 2. With 1, a late item would end one batch and fill the next, and `offer` gives at most one output.

## Consequences

- An item exactly `wait` after the first one belongs to the next batch, as in `sessions`.
- With `from_channel_live(ch, wait_ns, clock)`, an item can stay up to `wait_ns` longer than `wait`.
- It holds a list, so over a channel the rules in the README's "Chains over a channel" apply. Its main use, `send_all` right after it, works.
