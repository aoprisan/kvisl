# 5. Filter asks a question about an item it does not own

Status: accepted. Blood 0.0.22.

## Problem

`scan` gives one output per item, so a pipeline could not leave items out by a rule of the caller's.

## Options

- **Let `Step` return `Option<B>` and drop the `.None`s.** One trait for map and filter, but every `scan` would then be able to discard, and its docs could no longer promise one output per item.
- **A `filter_map` trait that takes the item by `move`.** More general, but a generic implementation that hands the item on is refused (compiler finding 2 in `CLAUDE.md`).
- **A `Keep` trait that reads the item and answers yes or no.** Chosen.

## Decision

`filter(source, f)` calls `f.keep(item)` once per item, in order, and passes on the items that get a yes. `keep` takes `mut f`, so a rule may depend on what came before.

## Consequences

- An item that passes is the one that came in: `keep` cannot change it. To change it as well, add a `scan`.
- `filter` discards items, and its name and docs say so.
- A filter that turns down everything pulls an endless source forever. `take` before the filter bounds the items read, and `take` after it bounds the items given.
