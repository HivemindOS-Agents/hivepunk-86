# Goal: file-hash-check

Checkable goal: `file_hash_check.py` (underscore name so the self-test can import it) computes SHA-256 by default, MD5/SHA-1 via `--algo`, prints `--json` with sorted keys, and exits 0 when all files match or no expected hash is given, 1 on any mismatch, and 2 on bad args, missing, or unreadable files.

Tasks:
1. Implement hashing, `--expected`, `--manifest`, `--json`, and exit codes 0/1/2.
2. Add `self_test.py` with a blocking socket and runtime fixtures inside this folder.
3. Document usage, untested areas, and verification in README.md.
4. Run `python3 self_test.py` and record its exact output and exit code.
