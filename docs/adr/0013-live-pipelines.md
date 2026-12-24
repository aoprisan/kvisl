# 13. A live source puts the time in the stream

Status: accepted. Extends ADR 9, and reverses one of its choices for live sources.

## Problem

`advance` lets a caller say what time it is, but a chain of sources has nobody to call it. A pipeline over a channel that goes quiet still held back its last result.

## Options

- **Let the time operators read a clock.** They would no longer be pure.
- **One wrapper that waits on a channel and runs any operator.** It needs a trait over `offer`, `advance` and `finish`, and a generic implementation of that is refused (compiler finding 2 in `CLAUDE.md`).
- **A source that gives items or the time, and operators that read both.** Chosen. ADR 9 turned this down because every operator would have to pass the time on. Limiting it to a time operator right after the channel avoids that.

## Decision

`from_channel_live(channel, wait_ns, clock)` gives `Live<T>`: an item, or `Now { at }` when none came for `wait_ns`. `debounce_live`, `sample_live`, `tumbling_live`, `tumbling_fold_live` and `sessions_live` take that and give what their namesakes give. After them the pipeline is an ordinary one.

The caller supplies the clock as a struct that implements `Clock`, because only the caller knows which clock stamped the items.

## Consequences

- Only one operator, the first after the channel, can use the time, except after `reorder_live` (ADR 17). `dedup` before `debounce_live` is not possible: do it on the producer's side.
- Two time operators in a row still have the old problem at the second one.
- The clock is read only when a wait runs out. A small `wait_ns` gives results sooner and wakes the thread more often.
- The five sources are nearly the same code. They can become one when the compiler takes the generic trait.
