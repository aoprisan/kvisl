# 33. Ticks at even times

Status: accepted.

## Problem

Something has to happen every second, such as reading a sensor. In Rx that is `interval`, which pushes ticks whether or not anybody is ready for them.

## Decision

`every(period_ns, clock)` is a source of `Stamped<Tick>`. `next` waits until a tick is due. Nothing runs between two calls, so there is no timer, thread or buffer.

- **The grid starts at the first `next`**, not when the source is built, as nothing in kvisl runs before that. The first tick is one period later.
- **Late ticks come as one**, the newest that is due, with `missed` for those before it. A burst would give a slow consumer work for times that are over. `at` is the time on the grid, so times do not drift.
- **`at` is the newest tick, not the first missed one.** The time operators read `at` as when something happened, and the newest is closest to now. leikari's keyed timers report the first one instead, as there it says how long a message was due.
- **`Ticks` is the pure part**: `advance(now)` like the time operators. `every` adds the clock and the waiting.

## Waiting

A source may not need a service, so `next` can use neither `std.sys.Clock.sleep` nor `std.tasks.sleep`. It waits with `recv_timeout` on a channel of its own that nobody sends to. That wakes when the task is cancelled, and goes by virtual time in tests. It makes a channel for each wait. Keeping one in the source would make the source linear, and then no operator could wrap it.

A consumer that is always late never waits, so `next` also looks whether its scope was cancelled.

## Consequences

- If the clock goes back, a new grid starts (ADR 35).
- The clock must count nanoseconds, unlike the other times in kvisl, where the unit is the caller's. `every_in(unit_ns, period, clock)` takes the period and gives the times in the caller's unit. It was added when a program with other items in milliseconds needed a struct only to divide. Its clock still counts nanoseconds: with one that counts whole units, a tick could be up to a unit late, as nobody can see how much of the unit has passed.
- `merge` takes turns and would wait for the slower input. Ticks and other items belong in one channel.
- A producer notices a closed channel only at the next tick, so up to one period later.
- On the VM `scope_cancelled` is always false. There only the wait notices a cancel, so cancelling is tested on the VM and on real threads.
- A test that reads `wait_clock_ns` and has no `fork` runs on the VM without being asked to.
