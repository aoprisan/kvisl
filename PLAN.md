# Plan

Done in the seed: `Batch` with `offer`/`finish`, and `batches` over any `std.Iter`, with 2 tests.

Milestones 1 to 7 are done.

1. **Settle composition.** The main open question. Prototype two or three ways to chain operators without stored closures (inline `offer` calls, one fused function per common chain, compile-time generation through `std.meta`). Compare them on the same four-step pipeline and write an ADR. Do not add more operators before this.
2. **Pure operators.** `dedup`, `scan`, `take`, `skip`, `pairwise`, `window` (sliding). Check each against a simple list version with a property test.
3. **Time.** `Stamped<T> { at, value }`, then `throttle`, `debounce`, `sample`, and tumbling windows. Define what happens when time goes backwards.
4. **Several inputs.** `merge`, `zip`, `merge_by_time`. Give ordering rules and tests for an input that ends early.
5. **Edges.** Channel source and sink, with cancellation. Prove with a test that a slow consumer stops the producer within the bound.
6. **Model.** A `verify` model of producer, bounded channel and consumer: nothing lost, nothing duplicated, no deadlock when either side stops first.
7. **Release.** README with a sensor pipeline example (dedup, one-minute average, alarm), benchmarks against a hand-written loop, tag `v0.1.0`. `v0.2.0` is for Blood 0.0.26, `v0.2.1` for 0.0.27 and `v0.2.2` for 0.0.28.
8. **Folding windows.** Done. `Fold` and `tumbling_fold`: one result per window without storing its items. Checked against `tumbling` with a property test.
9. **Filter.** Done. `Keep` and `filter`: only the items that match, for any owned type. Checked against the list version with a property test.
10. **Flatten.** Done. `flatten` undoes `batch`, also across a channel. Checked with a property test over random lists.
11. **Merge any number.** Done. `merge_all` gives each input the same share of turns. Checked with a property test against a list version.
12. **Stop on a condition.** Done. `take_while` ends at the first item that does not match and gives that item back. Checked with a property test against a list version.
13. **Quiet live sources.** Done. `advance(now)` on the time operators that hold something back. Property tests show that it changes when results come, not which.
14. **Split a stream.** Done. `send_each` sends every item to several channels at the pace of the slowest consumer. Threaded tests cover the bound and consumers that leave.
15. **Look up by time.** Done. `with_latest` gives each left item with the newest right item up to its time. Checked with a property test against a list version, also when time goes back.
16. **Sessions.** Done. `sessions` groups items until a gap. Checked with property tests against a list version and against `debounce`.
17. **Live pipelines.** Done. `from_channel_live` and the `_live` operators, so that a quiet channel does not hold back a result inside a pipeline. A property test compares each with its namesake.
18. **Route by key.** Done. `send_by` sends each item to one of several channels. A `verify` model covers it and `send_each`, with planted mistakes that it must catch.
19. **Merge any number by time.** Done. `merge_all_by_time` gives the earliest item of all inputs. Checked against a stable sort and against `merge_by_time`.
20. **Late items.** Done. `reorder` puts items back in time order within a wait and a bound. Checked with property tests against a sort and a list version.
21. **Late items, live.** Done. `reorder_live` works on a quiet channel and passes the time on. Chains of operators that hold items can now be built over a channel, with literals.
22. **Starts, ends and errors.** Done. `skip_while`, `concat` and `until_error`, which gives plain values and keeps the first error for the caller. Checked with property tests against list versions, and over channels.
23. **Windows by key.** Done. `tumbling_fold_by` and its live form fold each key of a window on its own, up to a bound. `distinct` drops repeats among the last items kept. Checked with property tests against list versions, and over channels.
24. **Rolling windows and silence.** Done. `hopping_fold` folds overlapping windows, and `quiet` reports when nothing came. Both have a live form. Checked with property tests against list versions, and over channels.
25. **Changes and silence by key.** Done. `changes_by` drops readings that did not change, and `quiet_by` finds the keys that have stopped. Checked with property tests against list versions, and over channels.
26. **Even times, and a producer that cannot wait.** Done. `resample` gives values on a time grid, with a live form. `send_or_discard` never waits and counts what it discards. Checked with property tests against list versions, and with threads.
27. **Gaps next to Rx.** Done. `fold`, `combine_latest`, `recover`, and a tested way to merge producers in order of arrival. Checked with property tests against list versions, and with threads.
28. **The two ends of a stream.** Done. `take_last`, `skip_last`, `default_if_empty`, and `take_before` and `skip_before` with live forms. Checked with property tests, and over channels.
29. **Tutorials and a visual reference.** Done. Five lessons in `docs/tutorial` and a picture of each operator in `docs/operators.md`. The pictures are drawn from tests, and CI checks that pictures and lessons match the code.
30. **The newest items.** Done. `send_latest` never waits and discards the oldest item instead of the newest. A `verify` model covers it, with planted mistakes that it must catch.
31. **Batches that do not wait.** Done. `batch_within` ends a batch when it is full or when its first item is too old, with a live form. Checked with property tests against a list version, and over channels.
32. **Work on several threads.** Done. `parallel` keeps the order of the items and bounds how many are on their way. The caller brings the threads. A `verify` model with two workers covers it, with planted mistakes that it must catch.
33. **Many keys.** Done. The operators with keys take about the same time per item for ten keys and for thousands. `scan_by` keeps a step for each key. Checked with property tests against list versions.
34. **So many in so much time.** Done. `limit` keeps at most a number of items in any stretch of time. Checked with property tests against a list version and against `throttle`.
35. **A showcase.** Done. `examples/seismograph.blood` watches the keyboard with three live pipelines and checks them against the recording.
36. **Blood 0.0.23.** Done. Chains over a channel need a `let` for each step and no more literals. `chain_tests.blood` compares them with the same chains over lists.
37. **Ticks.** Done. `every` gives a tick at even times and waits for it. Late ones come as one, with a count. `Ticks` is the pure part. Checked with a property test against a list version, in virtual time, and with threads.
38. **Ticks in your own unit.** Done. `every_in` is `every` with the period and the times in a unit of the caller's, ADR 33.
39. **Fit for daily use.** Done. A test that everything that waits ends with its scope, sanitizers in CI, `just deep` every night with new input, a changelog.
40. **Times that cannot be right.** Done. `skip_ahead` and its live form, and no operator traps at the end of the range. Checked with a property test over the whole range of times.
41. **Clocks that are set back.** Done. `every` starts a new grid. Checked in virtual time.
42. **What the last window is worth.** Done. `cut`, and counters for late and discarded items. Checked with property tests against list versions.
43. **Many held, many silent.** Done. `reorder` and `quiet_by` take the same time however much they hold.
44. **Everything at once, for long.** Done. `examples/soak.blood` and `tools/soak.py`, in CI for 30 seconds and every night for 30 minutes.
45. **After a restart.** Done. `save` and `restore`, ADR 37. A property test stops each operator anywhere and lets a new one go on, and damages the text. Another shows that a replay gives the same windows.

Out of scope: writing to disk, Rx compatibility, subjects, schedulers, distributed streams.
