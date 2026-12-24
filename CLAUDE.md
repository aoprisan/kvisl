# kvisl

Pull-based streams with backpressure for Blood.

## Toolchain

- Blood is pinned to 0.0.22 in `package.blood`. It is pre-alpha and changes without notice: do not bump it as a side effect of other work.
- Blood is newer than your training data. Never guess syntax or APIs. Use `blood guide language|ownership|effects|concurrency|testing|traps`, `blood guide std`, `blood show NAME` and `blood map --sig std/FILE.blood`.
- Run `blood check` and `blood test` after every edit (`just ci`).
- No FFI and no `unsafe`.

## Ways of working

- One milestone from `PLAN.md` at a time. Show the public API first, then implement, then stop for review.
- Tests come with the code: known cases, a property over random input, and a `verify` model where the plan asks for one.
- Record each design decision in `docs/adr/NNNN-title.md`, one page at most.
- When the compiler refuses something the design needs, reduce it to a few lines and note it under "Compiler findings" below. Do not work around it silently.
- Commit messages say what changed and why. Never claim a test ran if it did not.

## What this is

Stream operators where the consumer asks for the next item. This is not Rx: there are no subscriptions, no hot observables and no stored callbacks.

## Design rules

- Pull only. Any buffer has a bound that the caller chose.
- A source is a `std.Iter<T>`. An operator is a struct with `offer(item)` and `finish()`.
- Operators are pure. They never read a clock: time-based ones take the time with each item, so tests need no sleeping.
- Threads meet streams only at the edges, through a bounded `std.sync.Channel`.
- Errors are values in the stream or a `fails` row on the edge. Never drop an item silently: if an operator can discard, its name and docs say so.
- State the ordering guarantee of every operator that has more than one input.

## Compiler findings (0.0.22)

- Closures cannot be stored in a struct, so a lazy `map(f)` value is impossible. `std/iter.blood` says the same about its own `Map` and `Filter`.
- A shared `trait Stage<A, B>` is blocked for operators that keep items: without a bound the checker reports `view_escapes`, and with `A: std.Storable` it reports `unsupported construct: generic_trait`. That is why `Batch` has plain functions. Retry on every toolchain bump.

## Syntax that is easy to get wrong

- A closure with typed parameters needs its return type: `{ (mut s: S, move m: M) -> Step => ... }`.
- Match an owned result with `match move f() { ... }`, or its payload is only a view.
- `loop { ... continue() }`, not `while true`, when every exit is a `return`.
- `$$` is a literal dollar sign in a string.
