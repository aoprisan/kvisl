# 4. Threads

You will send items from one thread to another without letting them pile up.

## Send and receive

Threads meet at a channel. `send_all` pulls a source and puts each item in. `from_channel` is a source again:

```blood
test "two threads" {
    provide { std.tasks.PoolTasks } {
        let ch: std.sync.Channel<u64> = kvisl.channel(2)
        scope {
            let producer = fork {
                let source = Countdown { left: 5 }
                kvisl.send_all(mut source, ch.sink())
            }
            let doubled = kvisl.scan(kvisl.from_channel(ch), Double {})
            let got: Vec<u64> = []
            while doubled.next() is .Some(x) { got.push(x) }
            assert got == [10, 8, 6, 4, 2]
            assert std.tasks.Task.join_ok(move producer) == .All { count: 5 }
        }
        std.sync.Channel.release(move ch)
    }
}
```

## Backpressure

The channel above holds two items. When it is full, `send_all` waits, and does not ask its source for more:

```mermaid
sequenceDiagram
    participant S as source
    participant P as send_all
    participant C as channel (2)
    participant R as consumer
    P->>S: next()
    S-->>P: 5
    P->>C: 5
    P->>S: next()
    S-->>P: 4
    P->>C: 4
    P->>S: next()
    S-->>P: 3
    Note over P,C: Full. The producer waits.
    R->>C: next()
    C-->>R: 5
    P->>C: 3
    Note over P,C: There is room again.
```

So a slow consumer slows the producer down, all the way back to the source. This is backpressure. Memory stays bounded, and nothing is lost.

## A producer that cannot wait

You cannot ask a sensor to wait. `send_or_discard` never does. If the channel is full, it throws the item away and counts it:

```blood
test "a producer that cannot wait" {
    provide { std.tasks.PoolTasks } {
        let ch: std.sync.Channel<u64> = kvisl.channel(2)
        scope {
            let producer = fork {
                let source = Countdown { left: 5 }
                kvisl.send_or_discard(mut source, ch.sink())
            }
            // Nobody reads until the producer is done, so only two find room.
            let sent = std.tasks.Task.join_ok(move producer)
            assert sent == kvisl.SentSome { count: 2, discarded: 3, unsent: .None }
        }
        std.sync.Channel.release(move ch)
    }
}
```

The consumer gets the two oldest items here. If it needs the newest ones, use `send_latest(mut source, ch)`: it makes room by throwing away the oldest item in the channel.

## A channel that goes quiet

[Lesson 2](2-time.md) said that operators learn the time from the next item. On a live channel that item may never come. So `from_channel_live` also passes on the time, read from a clock that you give it. Use it with the `_live` form of an operator:

```blood
/// A clock for tests: ten seconds pass each time it is asked.
struct TestClock { at: u64 = 0 }

impl kvisl.Clock for TestClock {
    fn now(mut c: Self) -> u64 {
        c.at += 10
        c.at
    }
}

test "a channel that goes quiet" {
    provide { std.tasks.PoolTasks } {
        let ch: std.sync.Channel<kvisl.Stamped<u64>> = kvisl.channel(4)
        scope {
            let producer = fork { let _ = ch.send(kvisl.Stamped { at: 0, value: 7 }) }
            std.tasks.Task.join_ok(move producer)
            // Looks at the clock when nothing came for 100 microseconds.
            let live = kvisl.from_channel_live(ch, 100_000, TestClock {})
            let settled = kvisl.debounce_live(move live, 30)
            // The channel is still open, and no second item came.
            assert settled.next() == .Some(kvisl.Stamped { at: 0, value: 7 })
        }
        std.sync.Channel.release(move ch)
    }
}
```

In a program, the clock returns the real time, in the same unit as your items. Take one that is never set, such as `std.sync.wait_clock_ns`, and not the time of day. The rest stays the same.

## Something every second

`every` is a source that waits. It gives a tick at even times, here every millisecond:

```blood
/// The clock of this machine, in nanoseconds.
struct Machine {}

impl kvisl.Clock for Machine {
    fn now(mut _c: Self) -> u64 { std.sync.wait_clock_ns() }
}

test "something every millisecond" {
    provide { std.tasks.PoolTasks } {
        let ch: std.sync.Channel<kvisl.Stamped<kvisl.Tick>> = kvisl.channel(1)
        scope {
            let producer = fork {
                let ticks = kvisl.take(kvisl.every(1_000_000, Machine {}), 3)
                kvisl.send_all(mut ticks, ch.sink())
            }
            let ticks = kvisl.from_channel(ch)
            let count: u64 = 0
            // Here you would read a sensor. `tick.at` is the time on the grid.
            while ticks.next() is .Some(tick) { count += 1 + tick.value.missed }
            assert count >= 3
            assert std.tasks.Task.join_ok(move producer) == .All { count: 3 }
        }
        std.sync.Channel.release(move ch)
    }
}
```

Nothing runs while you do not ask. If you ask late, you get one tick with the number of those you `missed`, and never a burst. The next one is on the grid again, so the times do not drift.

It never ends by itself. Here `take` ends it. Without that, `send_all` stops at the next tick after the consumer has closed the channel. `Task.cancel` ends it at once, but cancels everything else in the same `scope` too, so join the others first. If your other items count seconds or milliseconds, `every_in` gives ticks in that unit. To mix ticks with other items, let both producers send into the same channel. This is not real-time: a tick is never early, but can be late by any amount.

## Slow work on several threads

`scan` handles one item at a time. If each takes long, let several workers share them. `parallel` has three sides: `feed` pulls the source, `work` runs your function, and `results` is a source again:

```blood
/// Stands for work that takes long.
fn square(p: kvisl.Parallel<u64, u64>) {
    let _ = p.work({ (move x: u64) -> u64 => x * x })
}

test "slow work on several threads" {
    provide { std.tasks.PoolTasks } {
        // At most 4 items are on their way at a time.
        let p = kvisl.parallel<u64, u64>(4)
        scope {
            let feeder = fork {
                let source = Countdown { left: 5 }
                p.feed(mut source)
            }
            let one = fork { square(p) }
            let two = fork { square(p) }
            let results = p.results()
            let got: Vec<u64> = []
            while results.next() is .Some(x) { got.push(x) }
            // In the order of the items, whichever was done first.
            assert got == [25, 16, 9, 4, 1]
            assert std.tasks.Task.join_ok(move feeder) == .All { count: 5 }
            std.tasks.Task.join_ok(move one)
            std.tasks.Task.join_ok(move two)
        }
        kvisl.Parallel.release(move p)
    }
}
```

It holds at most as many items as you say, so a single slow one cannot make the others pile up. If you stop reading before the end, call `p.stop()`, or the others wait forever. For work of less than about 10 microseconds, a plain `scan` is faster.

## More than two threads

| You want | Use |
|---|---|
| every consumer to get every item | `send_each` |
| each item to go to one consumer, chosen by key | `send_by` |
| several producers and one consumer | one channel, and `send_all` in each producer |

A channel closes when its last sender is gone. With several producers, keep a sender of your own until all of them are done, or a fast one may close the channel before a slow one starts. The [README](../../README.md#several-producers-one-consumer) shows how.

## One limit to know

A chain that starts at a channel needs a `let` for each step, because Blood cannot follow what is borrowed through nested calls. If you see `view_escapes`, this is why. The [README](../../README.md#chains-over-a-channel) has an example.

Next: [When things go wrong](5-errors-and-silence.md)
