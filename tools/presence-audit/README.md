# presence-audit

Offline audit of a `tools/` tree: every direct child folder must
contain a file named exactly `self_test.py`. `--strict` exits `1`
when any folder lacks it (including a misnamed test such as
`self-test.py` or `test_self.py`), `0` otherwise; bad arguments
or a missing/non-directory root exit `2` with empty stdout.
This folder also carries the CI workflow that gates merges on
that audit plus every folder's own test. Presence of
`self_test.py` alone proves nothing about a passed run - the
workflow below actually executes each one.

## CI workflow

File in this folder: `presence-audit.yml`. In the repository it
must live at `.github/workflows/presence-audit.yml` (GitHub only
discovers workflows there). Copy it there once:

~~~
mkdir -p .github/workflows
cp tools/presence-audit/presence-audit.yml .github/workflows/presence-audit.yml
# or regenerate it exactly:
python3 tools/presence-audit/presence_audit_ci.py --write .github/workflows/presence-audit.yml
~~~

On every `push` and `pull_request` it:

1. Checks out the repo and sets up Python 3.
2. Runs `python3 tools/presence-audit/presence_audit.py --strict tools/`
   - a missing or misnamed `self_test.py` in any `tools/*/`
     folder fails the job immediately.
3. Runs each `tools/*/self_test.py` **alone from inside its own
   folder** (`cd "$d" && python3 self_test.py`), so folder-local
   imports/fixtures behave as in the folder-alone host runs.
   The job fails if any folder lacks exactly `self_test.py`, if
   there are no tool folders, or if any test exits non-zero;
   remaining folders still run so all failures show in one log.

Verbatim workflow (identical to `presence-audit.yml` and to
`presence_audit_ci.WORKFLOW`):

~~~
name: presence-audit
on:
  push:
  pull_request:
permissions:
  contents: read
jobs:
  presence-audit-and-self-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.x"
      - name: Presence audit (strict)
        run: python3 tools/presence-audit/presence_audit.py --strict tools/
      - name: Run each tool self_test.py alone in its folder
        shell: bash
        run: |
          set -u
          fail=0
          shopt -s nullglob
          dirs=(tools/*/)
          if [ ${#dirs[@]} -eq 0 ]; then
            echo "::error::no tool folders under tools/"
            exit 1
          fi
          for d in "${dirs[@]}"; do
            if [ ! -f "$d/self_test.py" ]; then
              echo "::error::missing or misnamed self_test.py in $d (expected exactly $d/self_test.py)"
              fail=1
              continue
            fi
            echo "== $d"
            if ! (cd "$d" && python3 self_test.py); then
              echo "::error::self_test.py failed in $d"
              fail=1
            fi
          done
          exit "$fail"
~~~

## Validate the workflow locally

~~~
python3 presence_audit_ci.py            # structural check, exit 0/1
python3 presence_audit_ci.py --write PATH
~~~

With PyYAML installed the validator also full-parses the YAML
and checks the triggers/run steps; without it, only structural
checks run (no tabs, even indentation, required texts) and that
must not be reported as a full YAML parse. Note `on:` parses as
boolean `True` under YAML 1.1 - the validator accepts either.

## Self-test

Run folder-alone:

~~~
python3 self_test.py
~~~

Sockets blocked, temp fixtures only. Asserts the embedded
workflow is valid, `presence-audit.yml` is byte-identical to it,
the strict command / triggers / per-folder loop are present,
`--write` reproduces it exactly, bad args exit `2` with empty
stdout, and a Python mirror of the bash loop passes an all-good
tree and fails missing, misnamed (`self-test.py`,
`test_self.py`), non-zero-exit, and empty trees.

## Untested

- The GitHub Actions workflow itself has **not** been run on
  GitHub from here: placement under `.github/workflows/`, the
  `actions/checkout@v4` / `actions/setup-python@v5` versions,
  branch/PR triggers, and bash behaviour (`nullglob`, arrays)
  on `ubuntu-latest` are unconfirmed until a real push/PR run.
  The copies in this folder do not take effect until copied to
  `.github/workflows/presence-audit.yml` in the repo root.
- Full YAML parsing is only done when PyYAML is importable;
  the stdlib structural check is a subset, not a parser.
- The bash loop is mirrored in Python in the self-test, not
  executed; quoting/edge cases (spaces or newlines in folder
  names, symlinked folders) are untested.
- Whether every current `tools/*/` folder passes `--strict`
  and its own `self_test.py` depends on the live tree at merge
  time; this step touched no other tool folder.
- `self_test.mjs` / `self_test.sh` folders fail the strict
  audit by design (exact `self_test.py` required).
