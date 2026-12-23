# BASE-001 verification

Plan revision BASE-001.1 follows the foundation contract at 49f23d4. Author is
the Codex lead. All three obligations are new and owned by the library maintainers.

## Project profile

Use Blood 0.0.19 on Linux x86-64 with Clang 16+ and Python 3.11+ for the
process checks. Keep the mandatory checks `aps lint --strict` (APS 0.9.0)
and `blood check && blood test -k package_smoke` on a clean checkout.
Run the following methods and keep command output by revision in the
dev-loop evidence store and a summary in the PR.

- **static-analysis** runs `blood --frozen check` and checks the version pin,
  manifests and lock data against the README and the public import sites.
  Inspect all tracked Blood sources for executable initialization, terminal
  services and FFI use. No generated source or suppressions are expected.
- **example-test** runs `blood test -k package_smoke` and
  `python3 tests/consumer.py`. The latter builds the documented binary.
  Use real services and a synthetic pseudo-terminal, with no mocks.

## Obligations

- **PKG-LOCK@1** (error) — A clean build resolves the pinned library and
  separate consumer with the documented capabilities and FFI grants.
  Apply static-analysis to the repository packages. Expect the released
  compiler version, a frozen check with no manifest drift, documented grants
  matching dependencies, and no consumer access to library internals.
  Assume a matching compiler and access to locked dependencies. This checks
  declarations and visibility, leaving installation by Git revision to QUAL.
- **PKG-LABEL@1** (value) — A separate application draws a label into a
  headless grid through the library's public API. Apply example-test at unit
  scope to grid contents and at integration scope to the example binary
  with redirected streams. Expect the label at the chosen cell, blank
  surrounding space, exactly `eddacraft\n` on stdout, empty stderr and exit
  zero. Assume ASCII at a fixed size. Width and style coverage belongs to BASE-002.
- **PKG-MODE@1** (state) — Importing and using the headless API leaves the
  terminal unchanged. Apply example-test at integration scope to the same
  binary with a pseudo-terminal and compare termios before and after,
  checking for no unexpected output or escape sequences. Complement with
  static-analysis of the headless call path for transient mode changes.
  Assume POSIX terminal semantics. This cannot sample transient kernel state
  or establish interactive recovery, which belongs to TERM-001.

For each obligation the rejected alternatives list is empty. The compiler
already enforces the package boundary and one small binary probe covers both
process scenarios, minimizing builds, fixtures, review and maintenance. A
source check covers grants and transient calls the output checks cannot see.

## Mapping review

Codex reviewer `/root/fit`, independent of the author, reviewed BASE-001.1
against 49f23d4 and found no discrepancies. Disposition **PASS**.
