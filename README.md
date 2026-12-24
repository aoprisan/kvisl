# kvisl

Pull-based streams with backpressure for Blood.

**Experimental.** Blood is early pre-alpha, and so is this package. Do not use it to control real equipment.

The name: From Icelandic kvísl, a branch or fork of a river.

```sh
just setup   # install Blood 0.0.22
just ci      # check and test
```

## Example

A sensor sends a reading every second, often twice. Drop the repeats, average each minute, and say when the average crosses a limit:

```blood
fn alarms<I: std.Iter<kvisl.Stamped<u64>>>(move readings: I, limit: u64) -> Vec<bool> {
    let minutes = kvisl.tumbling(kvisl.dedup(move readings), MINUTE, 1000)
    let changes = kvisl.dedup(kvisl.scan(kvisl.scan(move minutes, Average {}), Alarm { limit }))
    let out: Vec<bool> = []
    while changes.next() is .Some(on) { out.push(on) }
    out
}
```

`Average` and `Alarm` are small structs that implement `kvisl.Step`. The whole program is in `sensor_tests.blood`, which runs with the tests.

## How it works

A source is any `std.Iter<T>`. Each operator wraps a source and is a source, so a pipeline is a nested call and nothing runs until you ask for the next item.

| Kind | Operators |
|---|---|
| Items | `dedup`, `scan`, `take`, `skip`, `pairwise`, `window`, `batch` |
| Time | `throttle`, `debounce`, `sample`, `tumbling`, over `Stamped<T>` |
| Two inputs | `merge`, `zip`, `merge_by_time` |
| Threads | `channel`, `from_channel`, `send_all` |

- Every buffer has a bound that you choose. `tumbling` gives a window that is too big in parts, marked `more`.
- `dedup`, `skip`, `throttle`, `debounce` and `sample` discard items, and say so in their docs.
- Time operators never read a clock. They answer when the next item, or the end, shows that time has passed.
- `send_all` pulls an item only after the last one is in the channel. If the consumer closes the channel, it stops and gives back the item it could not send.

The same operators also exist as plain values (`kvisl.Dedup.new()`, then `offer` and `finish`) for code that pushes items itself.

## Speed

`just bench` runs each pipeline next to the same work as a hand-written loop, over 20,000 items. Three runs on a shared cloud machine, median times:

| Pipeline | kvisl | By hand |
|---|---|---|
| dedup, scan, take, batch | 63 to 108 µs | 59 to 86 µs |
| dedup, one-minute average | 60 to 95 µs | 33 to 43 µs |

The average costs about twice as much because `tumbling` stores each window's items, while the loop keeps only a sum. The machine was noisy, so measure on your own.

The reasons behind the design are in `docs/adr`. See `PLAN.md` for what is done and what comes next.
