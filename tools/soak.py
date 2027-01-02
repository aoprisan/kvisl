#!/usr/bin/env python3
"""Runs examples/soak.blood and watches its memory.

    tools/soak.py [SECONDS] [MAX_GROWTH_MB]

The program checks by itself that nothing was lost. This adds the memory: what it uses over the last third of the
time may not be more than MAX_GROWTH_MB (16) above the third before. The first third is for warming up.
Needs Linux, for /proc.
"""
import pathlib, subprocess, sys, tempfile, time

root = pathlib.Path(__file__).resolve().parent.parent
seconds = int(sys.argv[1]) if len(sys.argv) > 1 else 60
allowed = float(sys.argv[2]) if len(sys.argv) > 2 else 16

with tempfile.TemporaryDirectory(prefix="soak-") as folder:
    program = pathlib.Path(folder) / "soak"
    subprocess.run(["blood", "build", "kvisl_examples.soak.main", "--release", "-o", str(program)], cwd=root, check=True)
    started = time.monotonic()
    running = subprocess.Popen([str(program), str(seconds)])
    samples = []
    try:
        while running.poll() is None:
            try:
                pages = int(pathlib.Path(f"/proc/{running.pid}/statm").read_text().split()[1])
            except (FileNotFoundError, IndexError, ProcessLookupError):
                break
            samples.append((time.monotonic() - started, pages * 4096 / 1e6))
            if time.monotonic() - started > seconds + 60:
                running.kill()
                sys.exit(f"WRONG: still running a minute after its {seconds} s: something waits for ever")
            time.sleep(0.2)
        status = running.wait()
    finally:
        if running.poll() is None:
            running.kill()

# The end, where everything stops, is not part of it.
during = [(at, mb) for at, mb in samples if 0 < mb and at < seconds - 0.5]
middle = [mb for at, mb in during if seconds / 3 <= at < 2 * seconds / 3]
last = [mb for at, mb in during if at >= 2 * seconds / 3]
if not middle or not last:
    sys.exit("WRONG: too short to measure the memory")
growth = max(last) - max(middle)
print(f"memory: at most {max(middle):.1f} MB in the second third and {max(last):.1f} MB in the last, {growth:+.1f} MB")
if growth > allowed:
    sys.exit(f"WRONG: more than {allowed} MB of growth")
sys.exit(status)
