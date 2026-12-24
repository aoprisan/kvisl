# 12. Sessions end after a gap and store their items

Status: accepted. Blood 0.0.22.

## Problem

`tumbling` splits at fixed times, so one burst of activity that crosses a boundary comes out as two windows.

## Decision

`sessions(source, gap, max)` keeps adding items until `gap` passes with none. It follows the operators that exist:

- The gap rule is that of `debounce`: a difference of exactly `gap` ends the session. A property test holds the two together.
- The bound is that of `tumbling`: more than `max` items come out in parts, marked `more`.
- Late items follow ADR 2, and `advance` follows ADR 9.

The result is its own type, `Session`, and not `Tumbled`. A session has no fixed start, and a shared `start` field would mean two things.

## Consequences

- A session starts at its first item. With late items, use the largest `at` for its end, not the last.
- A stream that never pauses is one endless session. It still comes out, in parts of `max` items.
- There is no version that folds, as `tumbling_fold` does for windows. Add one when a use needs it.
