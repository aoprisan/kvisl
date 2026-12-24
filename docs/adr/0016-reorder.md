# 16. Late items are put back in place before the operators, not inside them

Status: accepted. Extends ADR 2.

## Problem

ADR 2 counts a late item as arriving now. A reading that comes a few seconds late then lands in the wrong window, and `merge_by_time` gives time order only if its inputs have it.

## Options

- **Give every time operator a length to wait.** Each would need its own buffer and bound.
- **One operator that restores the order, placed before the others.** Chosen. The others stay as they are.

## Decision

`reorder(source, wait, max)` holds each item until one that is at least `wait` newer arrives. It holds at most `max` items. When it is full, the earliest comes out before the next is asked for.

An item that is later than `wait` still comes out, after newer ones. Discarding it would break the rule against silent loss, and the operators after it already handle late items by ADR 2.

One item can release several, so there is no `offer` form, as for `flatten` (ADR 6).

## Consequences

- Every item is delayed by about `wait`, in the time of the items. A channel that goes quiet holds back the last ones. There is no `_live` version yet.
- The output is in time order only if no item is more than `wait` late and `max` is never reached. Nothing reports when that fails: compare the times in the output if it matters.
- One item with a time far in the future releases everything that is held, and makes all that follow count as late.
- Taking an item out moves the ones behind it, so each costs up to `max` steps.
