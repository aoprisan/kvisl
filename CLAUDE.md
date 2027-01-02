# kvisl

Pull-based streams with backpressure for Blood.

## Toolchain

- Blood is pinned to 0.0.30 in `workspace.blood`. It is pre-alpha and changes without notice: do not bump it as a side effect of other work.
- Blood is newer than your training data. Never guess syntax or APIs. Use `blood guide language|ownership|effects|concurrency|testing|traps`, `blood guide std`, `blood show NAME` and `blood map --sig std/FILE.blood`.
- Run `blood check` and `blood test` after every edit (`just ci`). GitHub runs both on every push and pull request, in dev and with `--release --skip-tag vm` (`.github/workflows/ci.yml`): tests tagged `vm` use the simulated scheduler and are refused natively. The sanitizers run there as well, and `nightly.yml` runs `just deep`. A version bump changes `.github/actions/blood/action.yml` too.
- `just deep` runs the property and seeded tests on new input. A seed that fails there is a finding: repeat it with the same numbers.
- `just soak 60` runs everything at once and watches the memory. Run it after a change to the edges, `parallel` or what an operator holds.
- No FFI and no `unsafe`.

## Ways of working

- One milestone from `PLAN.md` at a time. Show the public API first, then implement, then stop for review.
- Tests come with the code: known cases, a property over random input, and a `verify` model where the plan asks for one.
- A new operator gets a picture in `diagram_tests.blood` and a place in `docs/operators.md`. Then run `python3 docs/build.py`. The code of the lessons is in `tutorial_tests.blood`.
- Record each design decision in `docs/adr/NNNN-title.md`, one page at most.
- When the compiler refuses something the design needs, reduce it to a few lines and note it under "Compiler findings" below. Do not work around it silently.
- Commit messages say what changed and why. Never claim a test ran if it did not.

## What this is

Stream operators where the consumer asks for the next item. This is not Rx: there are no subscriptions, no hot observables and no stored callbacks.

## Design rules

- Pull only. Any buffer has a bound that the caller chose.
- A source is a `std.Iter<T>`. An operator is a struct with `offer(item)` and `finish()`, plus a source that wraps another (`dedup(source)`), which is how operators chain. See `docs/adr/0001-composition.md`. An operator that gives several outputs for one item has only the source (`flatten`, `docs/adr/0006-flatten.md`, `reorder`, `tumbling_fold_by`, `hopping_fold`, `quiet_by`, `resample` and `take_last`), and so do `until_error` and `recover`.
- Where an operator needs a function, it takes a struct that implements `Step`, never a stored closure.
- Operators are pure. They never read a clock: time-based ones take the time with each item, so tests need no sleeping. A live source brings the time in as a value (`Live`, `docs/adr/0013-live-pipelines.md`), read from the caller's `Clock` at the edge. `every` is the one source that also waits (`docs/adr/0033-every.md`).
- Threads meet streams only at the edges, through a bounded `std.sync.Channel`.
- Errors are values in the stream or a `fails` row on the edge. Never drop an item silently: if an operator can discard, its name and docs say so.
- What waits ends when its task scope is cancelled (`cancel_tests.blood`, on real threads: the VM never reports a cancelled scope).
- Times come from outside. No operator may trap on any `u64`, so use `after` to add to a time. `guard_tests.blood` tries the whole range: add a new time operator there.
- An item that came goes through `seen`, which counts it if it is late. A time without an item goes through `told`.
- A new operator, and a new field in one, needs its line in `take_over` in `state.blood`, so that no text can make it trap or hang, and a function in `state_tests.blood`.
- A result that only the end of the input brings out says so with `cut`.
- State the ordering guarantee of every operator that has more than one input.

## Compiler findings (0.0.23)

Retry these on every toolchain bump. All but 6, 11 and some variants of 2 were confirmed on 0.0.23. On 0.0.25, 1, 3, 5, 7, 11 and 12 were retried: 12 is fixed, the others still hold. On 0.0.26, 1, 3, 5, 6, 7, 8, 11 and 12 were retried with small examples, with the same result: only 12 is fixed. On 0.0.27, 1, 3, 7, 8 and 11 were retried and still hold, except that calling a function in a field works, as it did on 0.0.26. On 0.0.28, the same five were retried, with the same result. The rest was not.

On 0.0.30, all but 9 were retried with small examples. 12 is fixed. Of 1, calling a function in a field works, and storing one that captures does not. Of 2, `from` in an impl is now a `syntax_error`, and without it the impl is refused with `view_escapes` as before. 6 is now refused with `derive_attr`. The others still hold.

1. Closures cannot be stored in a struct, so a lazy `map(f)` value is impossible. A field of type `fn(u64) -> u64` checks, but `(m.f)(x)` is `not_built_yet: construct: malformed`. `Step` is the answer to both.
2. A shared `trait Stage<A, B>` with `fn offer(mut s: Self, move item: A) -> Option<B> from {}` checks, and so does an impl for concrete types. A generic `impl<T: std.Storable>` that keeps or returns `item` is refused with `view_escapes`. Bounding the trait's own `A: std.Storable` gives `unsupported construct: generic_trait`, and a trait method with its own type parameter is `not_built_yet: trait_call`. Spelling the parameter `mut item: Option<A>` gets past the checker, but we do not rely on that.
3. In generic code, a value cloned or popped through a `mut` parameter counts as a borrow of it, even with `T: std.Storable + std.Clone`: `fn f<T: std.Storable + std.Clone>(mut v: Vec<T>) -> Option<Vec<T>> { .Some(v.clone()) }` is `view_escapes`. Take the field out with `std.mem.take`, clone or pop the local, and put it back.
4. A wrapped source that borrows (such as `take(from_channel(ch), 7)`) cannot go straight into a function that takes `move source`: `cannot_mutate_immutable_borrow`. Bind it with `let` first, then pass `move`.
5. An atomic method on a `view std.sync.Atomic<u64>` field fails with `unsupported construct: invalid_bir (rule 44)`, and on 0.0.25 with a `type_mismatch` that says why. Passing the field to a function that takes the atomic works.
6. `@derive` of a trait with type parameters is `not_built_yet: trait_call`, so `std.meta` cannot generate a generic pipeline.
7. In generic code, `match move ch.recv_timeout(5) { .Ok(x) => .Some(move x), .Err(.Timeout) => .None, .Err(.Closed) => .None }` is `view_escapes` for `x`. With one `.Err(why)` arm and a second `match why` inside it, the same code checks.
8. An explicit `from` row must also name a generic parameter that is moved into the result: `fn a<C: std.Storable>(ch: std.sync.Channel<u64>, move clock: C) -> S<C> from { ch }` is `view_escapes` until it says `from { ch, clock }`.
9. `blood check` does not find everything: some generic code is only refused when it is built for a source that borrows. So test every operator over a channel. (Before 0.0.23 a list of such sources could not go through a function at all, hence `MergeAllSource.new` and `add`.)
10. A call that wraps a source which borrows and also owns heap memory cannot be nested in another call: `tumbling(reorder(from_channel(ch), ..), ..)` is `view_escapes`. With a `let` for each step it works since 0.0.23 (`chain_tests.blood`). Before, it needed a struct literal, which is why `op` and `source` of the operators are `pub` (`docs/adr/0017-reorder-live.md`).
11. One type cannot implement a generic trait for two arguments: `impl Keep<u64> for S` next to `impl Keep<str> for S` is `overlapping_impl`. Hence `Before` and `BeforeLive`.
12. A type parameter that appears only in the trait's argument, as in `impl<T: std.Storable> Keep<Vec<T>> for S`, checks alone, but a call that needs it was `unbound_impl_param` until 0.0.25, which takes it. Give the struct the parameter too: `struct Before<T> { at: u64 }`.
13. New in 0.0.23: an `Iter` impl whose operator stores a clone of one type parameter must bound the others too. With `struct Op<F, R> { route: R, blank: F, all: Vec<F> }` and `o.all.push(o.blank.clone())`, `next` is refused with `next keeps a borrow in param 0` until it says `R: Route<A> + std.Storable`. Hence that bound on `tumbling_fold_by` and `scan_by`.

## Syntax that is easy to get wrong

- A closure with typed parameters needs its return type: `{ (mut s: S, move m: M) -> Step => ... }`.
- Match an owned result with `match move f() { ... }`, or its payload is only a view.
- `loop { ... continue() }`, not `while true`, when every exit is a `return`.
- `$$` is a literal dollar sign in a string.
