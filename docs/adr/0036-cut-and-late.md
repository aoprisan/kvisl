# 36. A result says when the end cut it short, and operators count what was late

Status: accepted. Extends ADR 2, 16 and 20.

## Problem

At the end of the input the open window comes out. An average over the first second of a minute looked just like one over all of it. The end also comes when a task is cancelled, so it happens each time a program stops.

And nobody could see how often something went wrong: late items counted as coming now, and nothing said how many there were.

## Decision

- `Tumbled`, `Session` and `Keyed` have a field `cut`, next to `more`. It is `true` if only the end of the input brought the result out.
- `tumbling_fold` and `hopping_fold` give `Stamped`, which other time operators take. A type of its own would break such chains, so there the operator says it: `op.cut()` and `cut()`.
- `hopping_fold` can have windows at the end whose time is over all the same. Those are not `cut`.
- `late` counts the items that came with an earlier time than one before them. A clock that is behind does not count. `too_late` of `reorder` counts what came out in the wrong order.
- `throttle`, `debounce` and `sample` count what they discard, as `limit` did.

## Rejected

- **Leaving the last window out.** That would drop items without a word.
- **Telling the end of the input from a cancelled task.** `from_channel` gives `.None` for both (ADR 3), and the result is as incomplete either way.

## Consequences

- `cut` has a default, so code that builds these values still compiles. A test that compares the last window has to change.
- `cut` does not say that something is missing, only that it may be.
- `debounce`, `sample` and `batch_within` also give what they hold at the end. They give items and not a sum over a time, so nothing in them is wrong, and they say nothing.
- The counters of an operator with a private `source` after it cannot be reached. Count before it then.
