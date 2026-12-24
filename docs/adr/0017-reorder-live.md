# 17. `reorder_live` passes the time on, and wrappers have public fields

Status: accepted. Blood 0.0.22. Extends ADR 13 and ADR 16.

## Passing the time on

`reorder` holds back its last items when a channel goes quiet. If `reorder_live` gave plain items, the operator after it would have the same problem. So it gives `Live<T>` again.

The time it passes on is the latest seen, less `wait`. An item up to `wait` late may still come, and must not count as late in the next operator. A property test checks that the pair gives what the plain pair gives, as long as nothing is later than `wait`.

This lifts the limit of ADR 13 for one case: `reorder_live` first, then one other `_live` operator.

## Public fields

In Blood 0.0.22 no function can return a value that borrows a channel and also owns heap memory (compiler finding 10). So `tumbling(reorder(from_channel(ch), ..), ..)` cannot be built. The same goes for any operator around a source over a channel that holds a list or text: `reorder`, `tumbling`, `sessions`, `window`, `batch`, `flatten`, or `dedup` of text.

A struct literal at the call site works. For that, `op` and `source` are now public on the 19 sources that have only those two fields. The alternatives:

- **A source that owns its end of the channel.** The library's handles are linear, and an ordinary struct cannot hold one.
- **Leave the fields private.** Then such a chain is only possible with a hand-written loop.

## Consequences

- The public fields are part of the API until the compiler lifts the limit. Then they can become private again, before a 1.0.
- `reorder`, `reorder_live`, `flatten`, `take_while` and the sources with several inputs have more state, so they cannot be written as literals. They cannot go around such a source.
- Doing the work before the channel, on the producer's side, avoids all this.
