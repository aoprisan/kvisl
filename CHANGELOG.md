# Changelog

Versions follow [Semantic Versioning](https://semver.org). Before 1.0 a minor version may break something; it says so here.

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
