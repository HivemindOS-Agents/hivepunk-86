# file-hash-check

opportunity: none

Compute SHA-256 (default) or MD5/SHA-1 file hashes; compare against an expected hash or manifest. Stdlib only.

## Usage

~~~
python3 file_hash_check.py FILE [FILE ...]
python3 file_hash_check.py --algo md5 --algo sha256 FILE
python3 file_hash_check.py --expected <hex> FILE
python3 file_hash_check.py --manifest MANIFEST
python3 file_hash_check.py --json FILE
~~~

Manifest lines are `<hash>  <path>`; blank lines and `#` comments are ignored. `--expected` requires exactly one file and is checked against the first `--algo`. `--json` prints one object with sorted keys: `algos`, `files` (each with `hashes`, `match`, `ok`, `path`), and `ok`.

## Exit codes

- `0`: all match, or no expected hash given.
- `1`: any mismatch.
- `2`: bad arguments, missing, or unreadable file/manifest.

## Untested

- Very large files (chunked reading is untested at scale), filenames with spaces in manifests, non-UTF-8 manifests, symlinks, directories as input, and hash collisions are untested.
- No run was performed while writing this step; no pass is claimed here. See ARTIFACTS.md.

## Verification

~~~
cd tools/file-hash-check && python3 self_test.py
~~~

Record its exact stdout and exit code after running it, in ARTIFACTS.md. The self-test imports `file_hash_check` directly by name (no `sys.path` manipulation, no `socket`), and creates fixtures in a temporary directory inside this folder.
