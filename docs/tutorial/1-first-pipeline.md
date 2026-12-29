# 1. Your first pipeline

You will make a source, put operators after it, and see what "pull" means.

## Set up

kvisl needs Blood 0.0.26. Make a project and add kvisl to it:

```sh
blood new demo
cd demo
blood pkg add https://github.com/aoprisan/kvisl.git --name=kvisl --rev=e837be9d348c72e4d26043e42e91fb0449452a3b
```

Add the code of these lessons to `main.blood` as you go, and run it with `blood test`. Later lessons use structs from earlier ones.

## A source

A source is anything that gives the next item when you ask, and `.None` when there are no more. In Blood that is `std.Iter<T>`:

```blood
/// Counts down from `left` to 1.
struct Countdown { left: u64 }

impl std.Iter<u64> for Countdown {
    fn next(mut c: Self) -> Option<u64> {
        if c.left == 0 { return .None }
        let now = c.left
        c.left -= 1
        .Some(now)
    }
}

test "a source" {
    let source = Countdown { left: 3 }
    assert source.next() == .Some(3)
    assert source.next() == .Some(2)
    assert source.next() == .Some(1)
    assert source.next() == .None
}
```

A source must go on giving `.None` once it has ended.

## An operator

An operator takes a source and is a source itself. `take` ends after a number of items:

```blood
test "an operator" {
    let source = kvisl.take(Countdown { left: 1_000_000 }, 2)
    assert source.next() == .Some(1_000_000)
    assert source.next() == .Some(999_999)
    assert source.next() == .None
}
```

The countdown could give a million items, but only two are ever made. **Nothing happens until you ask**, and then only as much as the answer needs:

```mermaid
sequenceDiagram
    participant You
    participant take
    participant Countdown
    You->>take: next()
    take->>Countdown: next()
    Countdown-->>take: 1000000
    take-->>You: 1000000
    You->>take: next()
    take->>Countdown: next()
    Countdown-->>take: 999999
    take-->>You: 999999
    You->>take: next()
    Note over take: Two are enough. It does not ask.
    take-->>You: None
```

This is what "pull" means. The consumer sets the pace, so a slow consumer never drowns in items.

## Your own functions

`scan` changes each item and `filter` picks some. In other libraries you would give them a closure. Blood 0.0.26 cannot store one, so you write a small struct:

```blood
struct Double {}

impl kvisl.Step<u64, u64> for Double {
    fn step(mut _f: Self, move x: u64) -> u64 { x * 2 }
}

struct AtLeast { limit: u64 }

impl kvisl.Keep<u64> for AtLeast {
    fn keep(mut f: Self, item: u64) -> bool { item >= f.limit }
}

test "a chain" {
    let doubled = kvisl.scan(Countdown { left: 5 }, Double {})
    let big = kvisl.filter(move doubled, AtLeast { limit: 5 })
    let got: Vec<u64> = []
    while big.next() is .Some(x) { got.push(x) }
    assert got == [10, 8, 6]
}
```

The struct can have fields, like `limit`. It can also change them, which is how `scan` keeps a running total:

![scan with a running total](../img/scan.svg)

## One result

`fold` pulls everything and gives one answer. Its struct has two parts: `add` takes an item, and `finish` gives the result and starts afresh.

```blood
struct Largest { seen: u64 = 0 }

impl kvisl.Fold<u64, u64> for Largest {
    fn add(mut f: Self, move x: u64) { f.seen = std.num.max(f.seen, x) }
    fn finish(mut f: Self) -> u64 {
        let largest = f.seen
        f.seen = 0
        largest
    }
}

test "one result" {
    let source = Countdown { left: 5 }
    let largest: Option<u64> = kvisl.fold(mut source, Largest {})
    assert largest == .Some(5)
}
```

It is an `Option` because an empty source has no largest item. You will use the same kind of struct for averages per minute in the next lesson.

## How to read the pictures

![dedup drops an item that equals the one before](../img/dedup.svg)

Time runs from left to right. The top line is what goes in, the box is the operator, and the bottom line is what comes out. The short bar is the end of the source.

Next: [Working with time](2-time.md)
