# 25. Docs that are checked against the code

Status: accepted. Blood 0.0.22.

## Problem

Blood changes without notice, and so does kvisl. Pictures and examples that were made by hand would soon show something that is no longer true, and nobody would see it.

## Decision

- Each picture is drawn from a test in `diagram_tests.blood`. The script reads the inputs, the call and the output that the test asserts. If an operator changes, its test fails first.
- The code of the lessons is in `tutorial_tests.blood`, and runs with the tests.
- `docs/build.py --check` compares both with the docs, and CI runs it. It needs only Python, no packages.
- The lessons use nothing from kvisl's own tests, because a reader's project cannot see those. They define their own small sources.

## Choices

- The output is drawn when it comes out, which is usually later than the time it belongs to. That is the part of a pull design that surprises people. For a few operators this would put many marbles in one place, so those are drawn at their own time, and the picture says so.
- The pictures are SVG files in the repository, not made on the fly, so that GitHub shows them. They follow the light or dark setting of the reader.

## Consequences

- The script reads the tests with patterns, not with a parser. A picture test must keep the shape of the others. If it cannot be read, the script stops and names it.
- The script does not run Blood. It trusts that the tests pass, and CI runs those in the same job.
