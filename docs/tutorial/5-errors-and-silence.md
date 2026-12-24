# 5. When things go wrong

You will stop at an error, try again, and notice a sensor that has gone silent.

## Stop at an error

A source that can fail gives `Result`s. `until_error` turns them into plain values, so that any operator can follow. It ends at the first error:

![until_error](../img/until_error.svg)

The examples read from a list again:

```blood
/// A list of lines as a source. Some of them are bad.
struct Lines { list: Vec<std.Result<u64, str>>, place: u64 = 0 }

impl std.Iter<std.Result<u64, str>> for Lines {
    fn next(mut l: Self) -> Option<std.Result<u64, str>> {
        if l.place == l.list.len() { return .None }
        let line = l.list[l.place].clone()
        l.place += 1
        .Some(move line)
    }
}

test "stop at an error" {
    let input: Vec<std.Result<u64, str>> = [.Ok(20), .Ok(21), .Err("bad line"), .Ok(22)]
    let readings = kvisl.until_error(Lines { list: move input })
    assert readings.next() == .Some(20)
    assert readings.next() == .Some(21)
    assert readings.next() == .None
    // `.None` alone does not say why it ended. Always ask.
    assert readings.take_error() == .Some("bad line")
}
```

**Always call `take_error` at the end.** Otherwise an error looks just like the end of the data.

## Try again

`recover` asks you what to do after an error. Give it another source to go on, or `.None` to give up:

```blood
/// Reads the same lines again after an error, but at most `tries` times.
struct Again { list: Vec<std.Result<u64, str>>, tries: u64 }

impl kvisl.Recover<str, Lines> for Again {
    fn after(mut f: Self, _error: str, given: u64) -> Option<Lines> {
        if f.tries == 0 { return .None }
        f.tries -= 1
        // Starts after what has already been given.
        .Some(Lines { list: f.list.clone(), place: given })
    }
}

test "try again" {
    let first: Vec<std.Result<u64, str>> = [.Ok(20), .Err("connection lost")]
    let second: Vec<std.Result<u64, str>> = [.Ok(20), .Ok(21), .Ok(22)]
    let readings = kvisl.recover(Lines { list: move first }, Again { list: move second, tries: 3 })
    assert readings.next() == .Some(20)
    assert readings.next() == .Some(21)
    assert readings.next() == .Some(22)
    assert readings.next() == .None
    assert readings.take_error() == .None
}
```

`given` is how many values have come out so far. Without it, 20 would come twice. Count your tries, as here: `recover` itself never gives up.

![recover goes on with a second source](../img/recover.svg)

## A sensor that stops

A dead sensor gives no error. It gives nothing at all, and that is easy to miss. `quiet_by` reports it:

```blood
test "find the sensor that stopped" {
    // Sensor 1 stops after 10. Sensor 2 goes on.
    let source = readings([(0, 120), (5, 230), (10, 121), (30, 231), (50, 230), (75, 231)])
    let silent = kvisl.quiet_by(move source, 60, 10, Sensor {})
    assert silent.next() == .Some(kvisl.KeyedQuietTime { key: 1, since: 10, until: .None })
    assert silent.next() == .None
}
```

`until: .None` means that it is still silent. If sensor 1 comes back, you get a second report with the time.

Two things to know:

- It learns the time from the other sensors. If all of them can stop at once, use `quiet_by_live`.
- It cannot know about a sensor that never sent anything.

`quiet_by` uses up the readings. To work with them too, give each use its own channel with `send_each`.

## Where to go from here

- [Operators](../operators.md) has a picture of each one, and helps you pick.
- `sensor_tests.blood` is a small complete program: it removes repeats, averages each minute, and raises an alarm.
