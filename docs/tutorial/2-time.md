# 2. Working with time

You will average readings per minute, calm down bursts, and deal with readings that arrive late.

## Items carry their own time

Time operators work on `Stamped<T>`: a value and when it happened. The unit is up to you, as long as you use the same one everywhere. These lessons use seconds.

The examples read from a list, with a source like the one in [lesson 1](1-first-pipeline.md):

```blood
/// A list of (time, value) as a source.
struct Readings { list: Vec<(u64, u64)>, place: u64 = 0 }

impl std.Iter<kvisl.Stamped<u64>> for Readings {
    fn next(mut r: Self) -> Option<kvisl.Stamped<u64>> {
        if r.place == r.list.len() { return .None }
        let pair = r.list[r.place]
        r.place += 1
        .Some(kvisl.Stamped { at: pair.0, value: pair.1 })
    }
}

fn readings(move list: Vec<(u64, u64)>) -> Readings { Readings { list: move list } }
```

## An average per minute

`tumbling_fold` cuts time into windows and gives one result for each:

```blood
struct Average { sum: u64 = 0, count: u64 = 0 }

impl kvisl.Fold<kvisl.Stamped<u64>, u64> for Average {
    fn add(mut f: Self, move r: kvisl.Stamped<u64>) {
        f.sum += r.value
        f.count += 1
    }
    fn finish(mut f: Self) -> u64 {
        let average = f.sum / f.count
        f.sum = 0
        f.count = 0
        average
    }
}

test "an average per minute" {
    // Times in seconds, temperatures in degrees.
    let source = readings([(0, 20), (20, 22), (40, 24), (70, 30), (100, 32)])
    let minutes = kvisl.tumbling_fold(move source, 60, Average {})
    // The first minute is over when the reading at 70 comes.
    assert minutes.next() == .Some(kvisl.Stamped { at: 0, value: 22 })
    // The second is over because the readings are.
    assert minutes.next() == .Some(kvisl.Stamped { at: 60, value: 31 })
    assert minutes.next() == .None
}
```

Each result has the time at which its window starts.

## When does a result come out?

![tumbling_fold gives a sum when the next window starts](../img/tumbling_fold.svg)

Look at the first window, from 0 to 10. Its sum comes out at 13, not at 10. **No operator reads a clock.** It learns that time has passed from the next item, or from the end. So the same input always gives the same output, and tests never sleep.

If your source can go quiet for long, you may not want to wait for the next item. [Lesson 4](4-threads.md) shows how.

## Bursts

Three operators thin out a stream. They differ in which item they keep:

| `throttle`: the first, then nothing for 10 |
|---|
| ![throttle](../img/throttle.svg) |

| `debounce`: the last, once it has been quiet for 10 |
|---|
| ![debounce](../img/debounce.svg) |

| `sample`: the last of each period of 10 |
|---|
| ![sample](../img/sample.svg) |

Use `throttle` to react at once but not too often, `debounce` to wait until something has settled, and `sample` for a steady rate.

To group a burst instead of thinning it, use `sessions`. It starts a new group after a gap:

![sessions](../img/sessions.svg)

## Late items

Readings from a network can arrive out of order. An operator counts a late item as if it came just now, so it may land in the wrong window. `reorder` puts items back in order first. You say how long to wait and how many items to hold at most:

```blood
test "late readings" {
    let source = readings([(10, 1), (65, 3), (50, 2), (130, 4)])
    let ordered = kvisl.reorder(move source, 30, 1000)
    let minutes = kvisl.tumbling(move ordered, 60, 1000)
    assert minutes.next() == .Some(kvisl.Tumbled { start: 0, items: [kvisl.Stamped { at: 10, value: 1 }, kvisl.Stamped { at: 50, value: 2 }], more: false })
}
```

The reading of 50 came after the one of 65, and is still in the first minute. A longer wait catches later items, but every result comes later too.

![reorder](../img/reorder.svg)

The marbles below the line are the late ones.

Next: [Several sensors](3-several-sensors.md)
