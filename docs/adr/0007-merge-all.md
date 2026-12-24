# 7. Merging many inputs takes turns, and waits its turn

Status: accepted. Blood 0.0.22.

## Problem

`merge` takes two inputs. Nesting it is not fair: in `merge(merge(a, b), c)`, `c` gets every second turn.

## Options

- **Tell callers to nest.** The shares depend on the shape of the nesting, which is easy to miss.
- **Take from whichever input is ready.** `std.Iter` has no way to ask that, and the order would then depend on timing.
- **A list of inputs, one item from each in turn.** Chosen.

## Decision

`merge_all(sources)` goes round the inputs in the order given. An input that ends drops out and the round goes on with the next one.

## Consequences

- The order depends only on the inputs, so tests are exact.
- All inputs must have the same type, because they share a `Vec`. `merge` still joins two different types of source.
- One slow input holds up the others. Threads that should not wait for each other can share one channel, each with its own sink.
