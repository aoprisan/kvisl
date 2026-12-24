# 6. Flatten is a source without `offer`

Status: accepted. Blood 0.0.22.

## Problem

`offer` gives at most one output per item. Taking a list apart gives many, so `batch` had no way back.

## Options

- **Let `offer` return a list.** Every operator would allocate a list to return one item.
- **`offer` for the list, then `poll` until it is empty.** A caller who forgets to poll loses items or grows the buffer.
- **Only a source.** Chosen, as for `merge` and `zip`, which have no `offer` either.

## Decision

`flatten(source)` holds one list, gives its items one by one, and asks for the next list when it is empty.

## Consequences

- The caller does not choose this bound directly. It is the largest list that the source makes, which was bounded where the list was made: `batch` by `size`, `window` by `size`.
- Batches need fewer channel operations per item (the gain is not measured), but the bound then counts batches. With a bound of `n` and batches of `m`, the producer can be about `(n + 2) * m` items ahead: the channel, one batch in hand and one being read.
- Code that pushes items itself needs no `flatten`: it can loop over the list.
