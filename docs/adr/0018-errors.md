# 18. A stream of results ends at its first error, and keeps it

Status: accepted. Blood 0.0.22. Extends ADR 8.

## Problem

ADR 8 stops a stream of `Result`s at its first error with `take_while`. But what comes out is still `Result`s, so every operator after it has to take them apart: `dedup`, `tumbling` and the rest work on plain values.

## Options

- **Every operator passes errors through.** Each gets a second path that has nothing to do with its work.
- **`next` can fail.** `std.Iter` does not allow that, and sources would no longer fit `for` or other code that takes an `Iter`.
- **One operator that gives plain values and keeps the error aside.** Chosen.

## Decision

`until_error(source)` gives the values up to the first error, then ends for good. `take_error` gives the error. `source` is public, so that a caller can go on with what is left.

## Consequences

- The operators after it see a normal end, so a window or a sum that is cut short by an error looks complete. The caller must ask `take_error` at the end. Nothing enforces this.
- In a longer pipeline the error is reached through the public `source` fields: `sums.source.source.take_error()`. That does not work behind an operator whose `source` is private, such as `flatten` or `merge` (ADR 17). Put `until_error` last in that case, or handle the errors before the merge.
- To go on after an error instead of stopping, use `filter`, or a `Step` that replaces it with a value.
- It has only the source form. An `offer` could not tell "error" from "nothing yet".
