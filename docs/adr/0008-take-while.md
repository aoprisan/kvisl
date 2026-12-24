# 8. Take while gives back the item that ended it

Status: accepted. Blood 0.0.22.

## Problem

A condition on an item can only be checked after the item has been taken from the source. The item that ends a `take_while` is therefore gone from the source and not in the output, yet it is often the one that matters: the first error, or the start of the next section.

## Options

- **Discard it and say so.** This is what most stream libraries do. It loses the error.
- **Give it as the last output.** The consumer then cannot tell it from an item that matched.
- **Look ahead in the source.** `std.Iter` cannot put an item back, so every source would need a buffer.
- **Keep it for the caller.** Chosen, as `zip` does with `take_unpaired`.

## Decision

`take_while(source, f)` uses the same `Keep` trait as `filter`. At the first no it ends for good, and `take_stopper` gives the item.

## Consequences

- A stream of `Result`s can stop at its first error and still report it, with no operator made for errors.
- `take_stopper` is on the source, so the caller needs that source in hand. Inside a longer pipeline it cannot be reached. Put `take_while` last if you need the item.
- The plain `TakeWhile` operator discards the item, and its docs say so. `offer` takes the item by `move`, so a caller who needs it must clone it first.
