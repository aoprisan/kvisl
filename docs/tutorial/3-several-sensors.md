# 3. Several sensors

You will put two streams side by side, and count per sensor in a stream that mixes many.

## Two streams

You have a temperature every 10 seconds and a pressure now and then. `with_latest` gives each temperature with the newest pressure:

```blood
test "two sensors side by side" {
    let temperature = readings([(10, 20), (20, 21), (30, 22)])
    let pressure = readings([(5, 1000), (25, 1003)])
    let both = kvisl.with_latest(move temperature, move pressure)
    let got: Vec<(u64, u64)> = []
    while both.next() is .Some(pair) {
        if pair.1 is .Some(p) { got.push((pair.0.value, p.value)) }
    }
    assert got == [(20, 1000), (21, 1000), (22, 1003)]
}
```

The right half is an `Option`, because there may be no pressure yet.

There is more than one way to join two streams. Ask yourself what one output should be:

| One output for each... | |
|---|---|
| item of the left stream | ![with_latest](../img/with_latest.svg) |
| change on either side | ![combine_latest](../img/combine_latest.svg) |
| item of both, in order of time | ![merge_by_time](../img/merge_by_time.svg) |

All three look at the times of the items, not at which one arrived first. So they wait for a stream that is quiet.

## One stream, many sensors

Often all sensors come in one stream. Then you need a key for each item. That is a `Route`:

```blood
/// Readings are sensor * 100 + degrees, so 121 is 21 degrees from sensor 1.
struct Sensor {}

impl kvisl.Route<kvisl.Stamped<u64>> for Sensor {
    fn key(mut _f: Self, item: kvisl.Stamped<u64>) -> u64 { item.value / 100 }
}
```

`tumbling_fold_by` then gives one result for each sensor and window:

```blood
struct Count { n: u64 = 0 }

impl kvisl.Fold<kvisl.Stamped<u64>, u64> for Count {
    fn add(mut f: Self, move _r: kvisl.Stamped<u64>) { f.n += 1 }
    fn finish(mut f: Self) -> u64 {
        let n = f.n
        f.n = 0
        n
    }
}

test "many sensors in one stream" {
    let source = readings([(0, 121), (10, 230), (30, 122), (70, 231)])
    let minutes = kvisl.tumbling_fold_by(move source, 60, 10, Sensor {}, Count {})
    let counts: Vec<kvisl.Keyed<u64>> = []
    while minutes.next() is .Some(c) { counts.push(c) }
    assert counts == [
        kvisl.Keyed { key: 1, start: 0, value: 2, more: false },
        kvisl.Keyed { key: 2, start: 0, value: 1, more: false },
        kvisl.Keyed { key: 2, start: 60, value: 1, more: false, cut: true },
    ]
}
```

## Every buffer has a limit

The `10` above is the most sensors it holds at once. **Everything in kvisl that can grow asks you for a limit.** What happens at the limit is always documented. Here, a window with more than 10 sensors gives its results in parts, marked `more: true`.

`changes_by` uses a key too. It keeps a reading only if that sensor's value changed:

![changes_by](../img/changes_by.svg)

In this picture the tens are the sensor, so 11 and 12 are from sensor 1.

Next: [Threads](4-threads.md)
