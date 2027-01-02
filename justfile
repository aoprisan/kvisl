export PATH := env_var('HOME') + "/.blood/bin:" + env_var('PATH')

default: ci

# Install the pinned compiler
setup:
    curl -fsSLo /tmp/blood-install.sh https://raw.githubusercontent.com/anomalyco/blood/v0.0.30/tools/install/install.sh
    sh /tmp/blood-install.sh --version 0.0.30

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

# The property and seeded tests on input that nobody has tried yet
deep times="30":
    tools/deep.py {{times}}

# Memory errors, then data races; needs clang's runtime (libclang-rt-18-dev on Ubuntu)
sanitize:
    blood test --asan --skip-tag vm
    blood test --tsan --skip-tag vm

# Everything at once for that many seconds, to see that nothing gets lost and the memory does not grow; needs Linux
soak seconds="60":
    tools/soak.py {{seconds}}

ci: check test check-docs
