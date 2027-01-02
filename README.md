# kvisl

Pull-based streams with backpressure for Blood.

**Experimental.** Blood is early pre-alpha, and so is this package. Do not use it to control real equipment.

The name: From Icelandic kvísl, a branch or fork of a river.

**Status:** version 0.3, for Blood 0.0.30 only. The operators are meant to be complete and correct, and this is what is checked: each against a plain
list version on random input, on every push also in release and with the address and thread sanitizers, and every night with thousands of inputs that
nobody has tried and half an hour of everything at once. What we cannot give is a stable compiler underneath. How the version numbers work is in the [changelog](CHANGELOG.md).

**[Tutorial](docs/README.md)** · **[Operators, with pictures](docs/operators.md)**

To use it in your project, with Blood 0.0.30.

```sh
blood pkg add https://github.com/aoprisan/kvisl.git --name=kvisl --tag=v0.3.0
```

To work on kvisl itself:

```sh
just setup   # install Blood 0.0.30
just ci      # check and test
```

![debounce gives the last item of a burst](docs/img/debounce.svg)

## Try it: a seismograph for your keyboard

![A curve of typing speed, with bursts and silences below it](docs/img/seismograph.gif)

```sh
just seismograph        # you type, Esc ends it
just seismograph demo   # somebody else types
```

Three pipelines watch your keys at once: `hopping_fold_live` measures the speed, `sessions_live` finds the bursts, and `quiet_live` notices that you have stopped while you are still thinking. At the end the same functions read the recording and find the same things in microseconds, because the time comes with each key.

It keeps when a key came and whether it was a letter, a space or a correction, never which key it was. It needs a Unix terminal. The program is [`examples/seismograph.blood`](examples/seismograph.blood).

## Example

A sensor sends a reading every second, often twice. Drop the repeats, average each minute, and say when the average crosses a limit:

```blood
fn alarms<I: std.Iter<kvisl.Stamped<u64>>>(move readings: I, limit: u64) -> Vec<bool> {
    let minutes = kvisl.tumbling_fold(kvisl.dedup(move readings), MINUTE, Average {})
    let changes = kvisl.dedup(kvisl.scan(move minutes, Alarm { limit }))
    let out: Vec<bool> = []
    while changes.next() is .Some(on) { out.push(on) }
    out
}
```

`Average` and `Alarm` are small structs that implement `kvisl.Fold` and `kvisl.Step`. The whole program is in `sensor_tests.blood`, which runs with the tests.

## How it works

A source is any `std.Iter<T>`. Each operator wraps a source and is a source, so a pipeline is a nested call and nothing runs until you ask for the next item.

| Kind | Operators |
|---|---|
| Ticks | `every` and `every_in`, a source that waits until the next one is due |
| Items | `dedup`, `distinct`, `scan`, `scan_by`, `filter`, `take`, `take_while`, `take_last`, `skip`, `skip_while`, `skip_last`, `default_if_empty`, `until_error`, `recover`, `pairwise`, `window`, `batch`, `flatten` |
| Time | `skip_ahead`, `throttle`, `limit`, `debounce`, `sample`, `batch_within`, `tumbling`, `tumbling_fold`, `tumbling_fold_by`, `hopping_fold`, `sessions`, `reorder`, `take_before`, `skip_before`, `changes_by`, `resample`, `quiet`, `quiet_by`, over `Stamped<T>` |
| Several inputs | `concat`, `merge`, `merge_all`, `zip`, `merge_by_time`, `merge_all_by_time`, `with_latest`, `combine_latest` |
| One result | `fold` |
| Live | `skip_ahead_live`, `take_before_live`, `skip_before_live`, `reorder_live`, `debounce_live`, `sample_live`, `batch_within_live`, `tumbling_live`, `tumbling_fold_live`, `tumbling_fold_by_live`, `hopping_fold_live`, `sessions_live`, `resample_live`, `quiet_live`, `quiet_by_live` |
| Threads | `channel`, `from_channel`, `from_channel_live`, `send_all`, `send_or_discard`, `send_latest`, `send_each`, `send_by`, `parallel` |

- Every buffer has a bound that you choose. `tumbling` and `sessions` give a group that is too big in parts, marked `more`. `tumbling_fold` holds no items at all.
- `dedup`, `distinct`, `filter`, `skip`, `skip_while`, `skip_ahead`, `throttle`, `limit`, `debounce`, `sample` and `with_latest` (on its right input) discard items, and say so in their docs.
- `with_latest(temperature, pressure)` gives each temperature with the pressure at that time, even if the two report at different rates.
- `take_before` stops at a time and `skip_before` starts at one. `take_before_live` also stops a quiet channel on time. It does not close the channel: do that when you are done, or the producer may wait for room.
- `take_while`, `take_before` and `zip` may take one item more than they give. `take_stopper` and `take_unpaired` hand it back.
- `until_error` turns a stream of `Result`s into plain values and stops at the first error. The operators after it only see an end, so always ask `take_error` when the stream is over.
- `tumbling_fold_by` gives one result per key and window, such as the average of each sensor per minute. `max_keys` bounds what it holds: a window with more keys gives partial results, marked `more`.
- `hopping_fold` gives overlapping windows, such as the average of the last 5 minutes, once a minute.
- `quiet` reports the times when nothing came, and discards the items. `quiet_live` reports a silence while it still lasts, such as a sensor that has stopped.
- `limit(source, 10, MINUTE)` keeps at most 10 items in any minute, for a receiver that takes no more. It counts what it discards.
- `scan_by` is `scan` with a step for each key, such as a running total for each sensor. If it had to forget a key, `op.forgotten()` says so.
- For a stream that mixes sensors, `changes_by` keeps a reading only if its value differs from the last one of the same sensor, and `quiet_by` finds the sensors that have stopped while others go on. Both watch at most `max_keys` keys. If `quiet_by` had to forget one, `forgotten` says so.
- `resample` gives the newest value at even times, such as every minute, and repeats it if nothing came. A sensor that has stopped looks steady there: use `quiet` to find it.
- `recover` goes on after an error with another source, for a retry or a fallback. Your struct gets the error and the number of values so far, and decides when to give up.
- `combine_latest` gives a pair each time either input has a new item. `with_latest` does so only for the left one.
- `tumbling` splits at fixed times. `sessions` splits where nothing happened for a while.
- `reorder(source, wait, max)` puts late items back in time order. Use it before `tumbling` or `merge_by_time` if items can arrive late.
- Time operators never read a clock. They answer when the next item, or the end, shows that time has passed. For a channel that may go quiet, start with `from_channel_live` and a `_live` operator:

  ```blood
  let settled = kvisl.dedup(kvisl.debounce_live(kvisl.from_channel_live(ch, 100_000_000, clock), 5 * SECOND))
  ```

  `clock` is a struct of yours that implements `kvisl.Clock`. Outside a pipeline, call `advance(now)` on the plain operator.
- `every(period_ns, clock)` gives a tick at even times, and `every_in` does so in your own unit. A consumer that asks late gets one tick with the number it missed, never a burst. It is not real-time: a tick is never early, but can be late by any amount.
- To send many small items between threads, send `batch(source, n)` and read `flatten(from_channel(ch))`. The channel's bound then counts batches. If items may come slowly, use `batch_within(source, n, wait)`: it holds none for longer than `wait`.
- `send_all` pulls an item only after the last one is in the channel. If the consumer closes the channel, it stops and gives back the item it could not send.
- `send_or_discard` never waits for the consumer. If the channel is full it discards the item and counts it. Use it for a sensor that cannot be held back.
- `send_latest` never waits either, but discards the oldest item in the channel instead. With a bound of 1 the consumer always gets the newest reading.
- `send_each` gives every item to several consumers. The slowest one sets the pace, and one that closes its channel is left out.
- `send_by` gives each item to one consumer, chosen by a key such as the sensor's number. Items with the same key stay in order.
- `parallel(ahead)` runs slow work on several threads and gives the results in the order of the items, with at most `ahead` on their way. [Lesson 4](docs/tutorial/4-threads.md#slow-work-on-several-threads) shows how. If the order does not matter, let the workers read one shared channel and `send_all` into another, as below.
- To merge several channels, make a `Vec` of `from_channel(ch)` and give it to `merge_all` or `merge_all_by_time`, or start with `MergeAllSource.new()` or `MergeAllByTimeSource.new()` and `add` each.
- Do not join the channels of one `send_by` again with `merge_all` or `merge_all_by_time`. The merge can wait for an empty channel while the producer waits for a full one. Use them for inputs that each have their own producer, or let a worker for each channel send into one shared channel, as below.

The operators with one input, except `flatten`, also exist as plain values (`kvisl.Dedup.new()`, then `offer` and `finish`) for code that pushes items itself.

### Several producers, one consumer

`merge` takes turns and waits for a quiet input. To get items in order of arrival, let every producer send into the same channel. It closes when its last sink goes, so keep one as a guard until all producers are done:

```blood
let guard = ch.sink()
scope {
    let consumer = fork { read(ch) }                          // pulls from kvisl.from_channel(ch)
    let one = fork { kvisl.send_all(mut kitchen, ch.sink()) }
    let two = fork { kvisl.send_all(mut garage, ch.sink()) }
    let _ = std.tasks.Task.join_ok(move one)
    let _ = std.tasks.Task.join_ok(move two)
    std.sync.Sink.release(move guard)
    std.tasks.Task.join_ok(move consumer)
}
```

This is a sketch: `edges_tests.blood` has complete versions, one of them with `send_by` and a worker for each key.

### Chains over a channel

A source that reads from a channel borrows it. Blood cannot follow that through nested calls, so give each step a name:

```blood
let ordered = kvisl.reorder_live(kvisl.from_channel_live(ch, 100_000_000, clock), 5 * SECOND, 1000)
let windows = kvisl.tumbling_live(move ordered, 60 * SECOND, 1000)
```

The first operator can take `from_channel(ch)` directly. If you see `view_escapes`, a `let` is missing. `chain_tests.blood` has more of these.

## In a program that runs for months

- **Use a clock that is never set**, such as `std.sync.wait_clock_ns`, for the stamps and for every `Clock`. The time of day gets corrected. If it goes back by an hour, the time operators see no time pass for an hour. `every` starts a new grid then and goes on.
- **Put `skip_ahead` first if the times come from somebody else.** The time operators believe the time of each item, and one that is far in the future makes all that follow count as late, for good. `skip_ahead(source, most, clock)` discards and counts what is more than `most` ahead of the clock, and `skip_ahead_live` does so after `from_channel_live`.
- **Look at `cut` before you believe the last result.** When the input ends or the task is cancelled, the open window comes out too, and items may be missing from it. `Tumbled`, `Session` and `Keyed` have a field for it. After `tumbling_fold` ask `op.cut()`, and after `hopping_fold` ask `cut()`.
- **Write down the counters.** `late()` says how many items came after a later one, `too_late()` of `reorder` how many it could not put back in place, `discarded()` what `throttle`, `limit`, `debounce`, `sample` and `skip_ahead` dropped, `forgotten()` how many keys did not fit, and `set_back()` how often the clock of `every` went back.
- **Save the state if a restart may not lose it.** `save(s.op)` gives what an operator holds as text, and `restore(mut s.op, text)` puts it into a new one with the same settings. Save between two calls of `next`, every operator of a chain at once, with the number of items pulled so far, and go on after that item. A text that does not fit is refused, but a changed number inside it can go unseen. kvisl itself writes nothing to disk. If your items stay in a log, you can read them again instead ([ADR 37](docs/adr/0037-starting-again.md)).
- **A key is a number.** If you make it from a name with a hash, two names can get the same one, and nothing notices.

## Speed

`just bench` runs each pipeline next to the same work as a hand-written loop, over 20,000 items. Three runs on a shared cloud machine, median times:

| Pipeline | kvisl | By hand |
|---|---|---|
| dedup, scan, take, batch | 78 to 79 µs | 51 to 53 µs |
| dedup, average with `tumbling_fold` | 43 to 65 µs | 39 to 45 µs |
| dedup, average with `tumbling` | 58 to 59 µs | 39 to 45 µs |

`tumbling` costs more because it stores each window's items. The machine was noisy, so measure on your own.

Between two threads, a million numbers cost this much each (median of 5 runs, 4 cores):

| Sent as | Bound | Time per item |
|---|---:|---:|
| Single items | 1 | 792 ns |
| Single items | 16 | 109 ns |
| Single items | 1024 | 71 ns |
| Batches of 64 | 16 | 60 ns |
| Batches of 256 | 16 | 24 ns |

So avoid a bound of 1 unless you need it, and send tiny items in batches.

`parallel(16)` on the same machine, time per item:

| Work per item | Loop | 1 worker | 2 workers | 4 workers |
|---|---:|---:|---:|---:|
| Almost none | 0 µs | 2.2 µs | 1.3 µs | 0.9 µs |
| 12 µs | 12 µs | 17 µs | 7.5 µs | 6.7 µs |
| 124 µs | 124 µs | 134 µs | 64 µs | 38 µs |
| 1.25 ms | 1250 µs | 1200 µs | 642 µs | 329 µs |

It pays off for work of about 10 µs and more.

`reorder` takes about the same time per item whether it holds ten or ten thousand, and `quiet_by` whether ten keys are silent or ten thousand: under 30 ns on the same kind of machine.

The reasons behind the design are in `docs/adr`. See `PLAN.md` for what is done and what comes next.

## Licence

[MIT](LICENSE)
