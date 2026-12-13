# readme-verification-check

opportunity: none

Check a tool folder's README contains the three things a
verifiable tool README needs: its exact self-test verification
command, a recorded-output section, and exit-code notes — so a
README that merely claims a pass without the command, the
recorded output, or the exit codes is flagged mechanically.

## What it does

For each folder argument, `README.md` inside it is checked for:

- `verification_command`: the exact text
  `cd tools/<folder-name> && python3 self_test.py`, where
  `<folder-name>` is the folder's basename. A command naming a
  different folder does not count.
- `recorded_output`: a Markdown heading containing `recorded`
  (case-insensitive), e.g. `### Last recorded run`.
- `exit_codes`: an `exit code` mention followed by standalone
  `0`, `1` and `2` tokens.

A folder with no `README.md` (or an unreadable one) fails all
three and is reported, not treated as an error. This tool only
checks that the notes are present; it does not run the other
tool's self-test and cannot confirm the recorded output is true.

## Use

~~~
python3 check_readme_verification.py [--json] [--check] [FOLDER...]
python3 check_readme_verification.py --json tools/my-tool
python3 check_readme_verification.py tools/alpha tools/beta
~~~

- No FOLDER: checks the current directory.
- Default output, one block per folder:

~~~
folder: alpha
verification_command: ok
recorded_output: ok
exit_codes: ok
ok: true
~~~

- `--json`: one line `{count,folders,ok}` (keys sorted); each
  folder entry is `{folder,path,ok,checks,missing}`.
- `--check`: accepted; checking (and the exit codes below) is
  the default behaviour with or without it.
- Library: `check_text(text, folder_name)`, `check_folder(path)`,
  `parse(argv)`.

## Exit codes

- 0: every checked folder's README passes all three checks
- 1: at least one folder is missing the verification command,
  the recorded-output section, or the exit-code notes
  (including a missing README.md)
- 2: bad arguments, or a FOLDER argument that is missing or not
  a directory (empty stdout, error on stderr)

## Self-test

Verify, exactly as the runner does:

~~~
cd tools/readme-verification-check && python3 self_test.py
~~~

Stdlib only, sockets blocked, no network. Fixtures are synthetic
tool folders with README.md files built in a temporary directory
by the test itself, so the test passes with only this folder
present and never depends on the real `tools/` tree. Covers the
exact-command folder-name match, each missing item, missing
README, text/JSON output, multiple folders, and exit 0/1/2.

### Last recorded run

No recorded run yet for the current bytes of this folder. This
writing step cannot execute `python3 self_test.py`, so no pass
is claimed here; the owner/host should run the verification
command above and replace this note with that run's exact
output and exit code.

## Untested

- A fresh run from this writing step: it cannot execute
  `python3 self_test.py`, so the confirmation of the current
  bytes is left for the owner/host with the command above.
- Whether a recorded-output section's contents are truthful:
  the checker verifies a heading exists, not that the output
  under it came from a real run.
- Exit-code notes in unusual formats (e.g. only a table cell
  `0/1/2`, or spelled-out numbers): only an `exit code` mention
  followed by standalone 0, 1 and 2 tokens is recognised.
- READMEs in other filenames/locations, non-UTF-8 READMEs
  (treated as missing notes), and symlinked folders beyond
  normal path handling.
