# 26. A producer that keeps the newest items

Status: accepted. Blood 0.0.22. Changes one choice of ADR 22.

## Problem

`send_or_discard` never waits and discards the item that finds no room. So under load the consumer sees old items and misses new ones. For a display or a controller the newest reading is the one that counts.

ADR 22 turned this down, because the producer has to take items out of the channel while the consumer reads from it, and "could then no longer say which side lost what".

## Decision

`send_latest(source, channel)` takes the oldest item out of a full channel and tries again. That objection does not hold for the count: only the producer discards, and it counts each item it takes out. So `count - discarded` is what the consumer got or will find.

It takes the channel and not a sink, because a sink cannot read. It has a result of its own, `SentLatest`, since `count` here includes items that were discarded later.

## Consequences

- With a bound of 1 the consumer always gets the latest item, and waits only if there is none.
- If the consumer takes an item just as the producer makes room, one item more than needed is discarded. The alternative is a lock around both sides.
- The newest item is never discarded, and the order stays.
- Several producers may discard each other's items. Their counts are right only together.
- `latest_tests.blood` has a `verify` model with four planted mistakes, and tests on threads.
