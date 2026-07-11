# C0 output-safe failure matrix

The code-level runtime gates and the final clean-archive Docker matrix are the
release authority. All normal container cases use `linux/amd64`, 4 GB, and two
CPUs unless the case intentionally changes those limits.

## Code and runtime evidence

- Full pytest: pending final count after documentation completion.
- Changed-path Ruff: passed.
- `git diff --check`: pending final run.
- Corrected-77: 77/77 tasks checkpointed; exact public schema; one call each;
  no deadline fallback; 82.99 s wall time.

## Docker matrix

Pending clean-archive image build. The release remains blocked until minimal
official environment, credentialed smoke, no-network, missing credentials,
invalid endpoint, forced timeout, kill checkpoint, and 4 GB / 2 CPU cases pass,
along with the complete inherited 19-case output-safe matrix.
