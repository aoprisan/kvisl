# 11. Looking up one stream in another follows the left input

Status: accepted. Blood 0.0.22.

## Problem

Two sensors report at different rates. `zip` pairs by position, which is wrong as soon as one skips, and `merge_by_time` interleaves without combining.

## Options

- **Give an output whenever either side changes.** This is "combine latest" in Rx. It gives more outputs than either input has, and the consumer must sort out which side moved.
- **Pair items within a tolerance.** Useful, but it needs a length to choose, a rule for several matches, and a buffer.
- **One output per left item, with the newest right item up to its time.** Chosen.

## Decision

`with_latest(left, right)` gives `(item, Option<latest>)`. At equal times the right item counts as already there. A missing right item is `.None`, so no left item is ever dropped. Late items follow ADR 2, each input on its own.

## Consequences

- To know that a right item is the newest, the operator has to see the one after it. On live inputs, an answer therefore waits until `right` has moved past the left item's time, or ended.
- The result can be old. The right item keeps its `at`, so the consumer can check its age.
- Right items that no left item needs are discarded, and the docs say so.
- For pairs in both directions, swap the inputs. There is no symmetric version.
