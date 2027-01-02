# 34. A guard keeps out times that cannot be right

Status: accepted. Extends ADR 2.

## Problem

The time operators take the time from each item and never go back. One item with a time far in the future moves them there for good: every later item counts as late and falls in that one window. In a test with 1000 items and one bad time, `tumbling_fold` gave 6 windows instead of 100. ADR 2 told the caller to filter such times out, but there was nothing to do it with, and the README did not say so.

And at the very end of the range, `resample` and `hopping_fold` trapped, because they added to a time without looking.

## Options

- **A limit in every time operator.** Each needs one more number, and they can still disagree.
- **Refuse a jump of more than so much from the item before.** It needs no clock. But after a real pause that is longer, everything is refused for ever.
- **Compare with a clock, in an operator of its own before the others.** Chosen.

## Decision

`skip_ahead(source, most, clock)` discards an item whose time is more than `most` after the clock's. `discarded` counts them. `skip_ahead_live` does the same after `from_channel_live` and passes the time on. The plain `SkipAhead` takes the time with each `offer` and reads no clock.

No operator traps on any time. A grid time past the largest one does not exist, and the operators end there.

## Consequences

- It reads a clock for each item, so it belongs at the edge, like `from_channel_live`. Over a recording, give it a clock that says when the recording ended.
- An item that is too old passes. It moves nothing, and `late` counts it.
- It believes the clock. `from_channel_live` tells the time of its own clock, which nothing checks.
- Nobody has to use it. Without it, ADR 2 holds as before.
