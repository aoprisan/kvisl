# kvisl docs

New here? Start with the tutorial. Each lesson takes a few minutes and builds on the one before.

1. [Your first pipeline](tutorial/1-first-pipeline.md): sources, operators, and what "pull" means
2. [Working with time](tutorial/2-time.md): averages per minute, bursts, late items
3. [Several sensors](tutorial/3-several-sensors.md): joining streams, and one stream with many keys
4. [Threads](tutorial/4-threads.md): channels, backpressure, and channels that go quiet
5. [When things go wrong](tutorial/5-errors-and-silence.md): errors, retries, sensors that stop

Looking something up?

- [Operators](operators.md): what each one does, with a picture, and which one to pick
- [Design decisions](adr): why things are the way they are

## Keeping the docs true

The pictures are drawn from `diagram_tests.blood`, and the code of the lessons is in `tutorial_tests.blood`. Both run with the tests. After a change to either:

```sh
blood test
python3 docs/build.py           # draws the pictures again
python3 docs/build.py --check   # CI runs this
```
