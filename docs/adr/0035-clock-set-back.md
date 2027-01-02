# 35. If the clock goes back, `every` starts a new grid

Status: accepted. Extends ADR 33.

## Problem

`every` waited until the clock reached the next tick. If somebody set the clock back by an hour, it waited an hour and a bit.

## Decision

The next tick is never more than one period away, unless the clock went back. So when it is, `every` starts a new grid from the time that the clock has now, and the next tick comes one period later. `set_back` counts it.

`Ticks`, the pure part, stays as it was: nothing is due until time has caught up. It cannot know whether its caller has corrected a clock or has two of them.

## Consequences

- After such a tick `at` is earlier than before. That is what the clock says. A time operator behind it counts the ticks as late until the clock has caught up, and its windows stand still.
- So the docs of `Clock` now say to use one that is never set, such as `std.sync.wait_clock_ns`. Then none of this happens.
- A clock that jumps forward gives one tick, with the ones in between as `missed`.
