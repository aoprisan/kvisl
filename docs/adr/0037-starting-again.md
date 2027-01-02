# 37. Starting again: save the state, or read the items again

Status: accepted.

## Problem

A program that stops loses its open windows, its last value for each key and what `reorder` holds. Our first answer was only to read the items again. That is not enough for a running total, which needs all items there ever were, or if nobody keeps the items for as long as a window lasts.

## Options

- **kvisl writes to disk.** It would need a capability, and it does not know where the input stood, without which a state means nothing.
- **Each operator's state is a public struct.** Then every field is a promise.
- **Text out, text in, and the caller keeps it.** Chosen.

## Decision

`save(op)` gives what an operator holds as JSON, and `restore(mut op, text)` puts it back into one that was built with the same settings. All operators that wrap one source and have an `op` can do it. For that, `tumbling_fold_by`, `hopping_fold`, `quiet_by`, `reorder` and `resample` and their live forms now have a public `op` and `source` too.

- **Save between two calls of `next`**, all operators of a chain at once, together with the number of items pulled from the input. Write all of it in one step, such as one `std.sys.Fs.write`. After a restart, go on with the item after that number.
- **What the caller brought needs `@derive(std.Json)`**: the items, and a `Fold`, `Step`, `Keep` or `Route`.
- **`restore` looks before it takes.** Other settings, a list over its bound, a time before another that it must follow, or links that run in a circle are `Unfit`, and the operator stays as it was. So a damaged file cannot make an operator trap or hang. It can still hold a wrong number: if others can write the file, sign it.
- **The input must still go on.** At its end the open windows come out, marked `cut`, and are gone from the state. A state from after that is refused or empty.

A property test stops each operator anywhere, saves it, and lets a new one go on. The results are those of one that never stopped. It also damages the text.

## Or read the items again

The operators read no clock, so the same items give the same results, and a program whose items stay in a log needs no state. Read from the start of the first window whose result has not been used. This holds for items in time order. A late item counts in the window that was open when it came, so put `reorder` first or start a window earlier.

## Consequences

- A result that went out after the last save comes again after a restart. The receiver has to know it by its key and the start of its window.
- The text is for the same version of kvisl. Another may refuse it, and the changelog will say so. Then read the items again.
- Not saved: what is in a channel, one item for each input in `zip`, `merge_by_time`, `with_latest` and the like, the rest of a list in `flatten`, `take_last`, `parallel`, and the grid of `every`, which starts anew. Save before such a step or put it after the last operator with a state.
- `skip_ahead` reads a clock, but only to refuse times after now. In a replay, what it refused before could pass.
