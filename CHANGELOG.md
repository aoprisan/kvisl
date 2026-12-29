# Changelog

Versions follow [Semantic Versioning](https://semver.org). Before 1.0 a minor version may break something; it says so here.

## Unreleased

For Blood 0.0.26. Version 0.1.0 does not compile with it. Nothing changes for your code, unless you gave `recover` a source that is not `std.Storable`.

## 0.1.0 (2026-12-26)

The first release, for Blood 0.0.23.

- Sources that are pulled, and operators for items, time, several inputs and keys: see [the pictures](docs/operators.md).
- `Live` pipelines for channels that go quiet, and ticks with `every` and `every_in`.
- Threads at the edges: `channel`, `send_all`, `send_each`, `send_by`, `parallel` and others. All end when their scope is cancelled.
