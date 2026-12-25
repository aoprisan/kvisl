# 31. A program to show

Status: accepted. Blood 0.0.22.

## Problem

The README showed pictures and fragments. Nothing could be run without writing a program first.

## Decision

A seismograph for the keyboard, in a package of its own under `examples/`. The repository becomes a workspace for that, so the toolchain is now named in `workspace.blood`.

- **The viewer is the source.** No account, no hardware and no file is needed. `demo` types for those who only want to look, and for CI.
- **It shows what a plain loop has no answer for.** Silence is noticed while it lasts, and the same functions run live and on a recording.
- **It checks itself.** The program fails if the two do not find the same things.

`stty` switches the terminal to single keys, run as a child process. Blood's `terminal` package can do that too, but needs access to libc, and a dependency would be the larger part of the example.

## Consequences

- It only runs on Unix.
- The clock that the live operators see runs 50 ms behind, so that a key on its way through the channels never counts as late. If the machine stalls for longer than that, the live pipelines can find something else than the recording, and the program says so.
- Each pipeline has a channel and a thread of its own. `send_each` feeds them, so the slowest sets the pace.

## Rejected

An access-log monitor, which is more useful but needs a log and a parser that has nothing to do with streams. A dashboard for sensors, which the tutorial already builds.
