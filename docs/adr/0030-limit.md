# 30. So many in so much time

Status: accepted. Blood 0.0.22. Extends ADR 2.

## Problem

A receiver may take ten messages a minute and no more. `throttle` gives one every six seconds, which cuts short bursts that would be fine.

## Decision

`limit(source, count, per)` keeps an item if fewer than `count` were kept in the last `per`. So no stretch of that length ever has more, wherever it starts. The others are discarded and counted in `discarded`.

It remembers the times of the last `count` items it kept.

## Rejected

- **Counting in fixed windows** needs one number only, but lets twice as many through around the end of a window.
- **A token bucket** also needs one number, but it lets more than `count` through in some stretches.
- **Holding items back** until there is room again. It needs a bound and a choice of what to discard when that is full. `batch_within` and the bound of a channel already do that for a receiver that is slow and not limited.

## Consequences

- With a `count` of 1 it gives the same as `throttle`. A property test says so.
- It holds back nothing, so it needs no live form.
