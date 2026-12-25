export PATH := env_var('HOME') + "/.blood/bin:" + env_var('PATH')

default: ci

# Install the pinned compiler
setup:
    curl -fsSLo /tmp/blood-install.sh https://raw.githubusercontent.com/anomalyco/blood/v0.0.22/tools/install/install.sh
    sh /tmp/blood-install.sh --version 0.0.22

check:
    blood check

test *args:
    blood test {{args}}

# Compare each pipeline with a hand-written loop
bench:
    blood bench

# The seismograph for your keyboard, or with `demo` for somebody else's
seismograph *args:
    blood run --release kvisl_examples.seismograph.main -- {{args}}

# Draw the pictures of the docs again
docs:
    python3 docs/build.py

# Check that the docs match the code
check-docs:
    python3 docs/build.py --check

ci: check test check-docs
