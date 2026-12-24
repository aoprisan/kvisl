# 15. Merging many inputs by time looks at every input

Status: accepted. Blood 0.0.22.

## Problem

`merge_all` takes any number of inputs but ignores time. `merge_by_time` follows time but takes two. Nesting it works only for a number that is known when the program is written, because each level is a new type.

## Decision

`merge_all_by_time(sources)` holds the next item of each input and gives the earliest. At equal times the input given first goes first, so for two inputs it equals `merge_by_time`. A property test checks that. As in ADR 7, all inputs have one type and an input that ends drops out.

To find the earliest it looks at every input. A heap would need fewer steps with many inputs, but it needs an extra rule to keep ties in order. We have not measured where a heap would win.

## Consequences

- One quiet input holds up all the others, because its next item might be the earliest.
- It cannot safely join the channels of one `send_by`. The merge can wait for an empty channel while the producer waits for room in a full one. `edges_tests.blood` shows this on the real code. `merge_all` has the same problem.
- It is meant for independent sources, such as one channel per sensor, each with its own producer.
- A list of sources that read from channels does not compile in Blood 0.0.22 (compiler finding 9). `new` and `add` build the same operator one input at a time. `merge_all` had this fault from the start, because its tests used only lists. It now has `new` and `add` too.
- `channel_tests.blood` runs the other operators over a channel. None of them has this fault.
