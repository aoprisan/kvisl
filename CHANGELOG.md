# Changelog

Versions follow [Semantic Versioning](https://semver.org). Before 1.0 a minor version may break something; it says so here.

## 0.3.0 (not released)

For Blood 0.0.30.

- **May break:** `Tumbled`, `Session` and `Keyed` have a new field `cut`: the input ended, or its task was cancelled, before the window was known to be over. It is `false` if you leave it out, so code that builds or reads them still compiles. But a comparison with the last window of a stream now needs `cut: true`.
- New: `skip_ahead` and `skip_ahead_live` discard and count items with a time that cannot be right yet.
- New: `save` and `restore` for the state of an operator. `tumbling_fold_by`, `hopping_fold`, `quiet_by`, `reorder`, `resample`, `take_while` and their live forms have a public `op` and `source` for it.
- New: `cut()` after `tumbling_fold` and `hopping_fold`; `late()` on everything that goes by time; `too_late()` on `reorder`; `discarded()` on `throttle`, `debounce` and `sample`; `set_back()` on `every`.
- Fixed: `resample` trapped on a time near the largest one, and `hopping_fold` too if it hops by 1.
- Fixed: `every` waited until the clock had caught up if it was set back. It now starts a new grid.
- Faster: `reorder` no longer moves everything it holds for each item, and `quiet_by` no longer walks past the keys that it has reported.

## 0.2.3 (2027-01-01)

For Blood 0.0.30. The library is the same as in 0.2.2.

## 0.2.2 (2026-12-30)

For Blood 0.0.28. The library is the same as in 0.2.1.

## 0.2.1 (2026-12-30)

For Blood 0.0.27. The library is the same as in 0.2.0.

## 0.2.0 (2026-12-29)

For Blood 0.0.26. Version 0.1.0 does not compile with it.

- **May break:** `recover` only takes a source that is `std.Storable`. Nothing else changes for your code.

## 0.1.0 (2026-12-26)

The first release, for Blood 0.0.23.

- Sources that are pulled, and operators for items, time, several inputs and keys: see [the pictures](docs/operators.md).
- `Live` pipelines for channels that go quiet, and ticks with `every` and `every_in`.
- Threads at the edges: `channel`, `send_all`, `send_each`, `send_by`, `parallel` and others. All end when their scope is cancelled.
