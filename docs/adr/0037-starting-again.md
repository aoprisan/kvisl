# 37. No state on disk: a program starts again from the items

Status: accepted.

## Problem

A program that stops loses its open windows, its last value for each key and what `reorder` holds.

## Options

- **Each operator can save its state.** The state holds the caller's types and folds, so each would need a way to bytes and back, and every change of a field would be a change of a file format. And it is only right together with the place in the input that it belongs to, which kvisl does not know.
- **Read the items again.** Chosen. The operators read no clock, so the same items give the same results.

## Decision

kvisl writes nothing. Keep the items where they can be read again, such as a log or a stream of NATS JetStream. After a restart, read from the start of the first window whose result has not been used, with `skip_before` if the log gives more than that.

A property test checks it: from the start of any window on, a replay gives the same windows as the whole input.

## Consequences

- This holds for items in time order. A late item counts in the window that was open when it came, so a replay that starts after the item that made it late can put it elsewhere. Put the order right first, with `reorder`, or start a window earlier.
- A result that had gone out before the program stopped can come again. The receiver has to know it by its key and the start of its window.
- Windows marked `cut` come from a program that stops. Do not write those down as done, and the replay gives the whole one.
- `changes_by`, `scan_by` and `quiet_by` remember for longer than one window. `changes_by` says a value once too often after a restart, and `quiet_by` does not know a key that has not spoken since. A running total in `scan_by` needs all items, or a start value of the caller's.
- `skip_ahead` reads a clock, but only to refuse times after now. In a replay, what it refused before could pass.
