#!/usr/bin/env python3
"""Run a folder's self_test.py alone and record/check deterministic output.
Usage: python3 selftest_normalizer.py [FOLDER] [--check] [--json] [--timeout SECONDS]
Default FOLDER is this file's folder. Writes FOLDER/SELFTEST_OUTPUT.md with
the child's combined stdout/stderr, exit code and status.

Temp-path normalisation (the point of this tool): before rendering, every
known temp root and any generic tmp prefix (e.g. /tmp/tmpAbC123, also under
/private/tmp, /var/tmp, and macOS /var/folders/.../T/tmp*) in child output
is replaced with <tmp>. Known roots include the target folder itself when
it is under a temp dir, tempfile.gettempdir(), and any roots passed to
normalize()/render(), each also in its os.path.realpath() form so symlinked
temp layouts (/tmp -> /private/tmp on macOS, symlinked $TMPDIR, etc.) are
normalised too. So a child that prints its own absolute temp path yields
reproducible SELFTEST_OUTPUT.md that can pass a fresh --check.
Normalisation is idempotent.

--check: writes nothing; exit 0 only if file matches a fresh run.
--json: one-line JSON {folder,exit_code,passed,output_file,child_exit_code,
status,check,written}; exit codes unchanged; bad args/missing folder exit 2
with empty stdout (no JSON), error on stderr.
Exit 0 pass/fresh-check, 1 child fail/timeout/missing or stale/missing check,
2 bad args/missing folder. Stdlib only, no network, stdin inherited.
Library: normalize(text, roots=None), run_folder(folder, timeout, roots=None),
render(result, roots=None), parse(argv)->(folder,check,timeout,as_json)."""
import json, os, re, subprocess, sys, tempfile
TICK3 = chr(96) * 3
OUT_NAME = 'SELFTEST_OUTPUT.md'
TEST_NAME = 'self_test.py'
# Generic per-run temp prefixes. /var/folders/.../T/tmp* is the macOS
# $TMPDIR shape; /var/tmp/tmp* and /private/... variants are covered too.
_TMP_RE = re.compile(r'(?:/private)?/(?:var/)?tmp/tmp[^\s/\'"]*|(?:/private)?/var/folders/[^\s/\'"]*/T/tmp[^\s/\'"]*')
# Windows-style %TEMP% per-run prefixes, e.g. C:\Users\x\AppData\Local\Temp\tmpAbC1\good
_WIN_TMP_RE = re.compile(r'[A-Za-z]:\\(?:[^\\\s/\'"]+\\)*?Temp\\tmp[^\\\s/\'"]*', re.IGNORECASE)
# After a known root (e.g. a macOS gettempdir() such as
# /var/folders/xx/T) is replaced with <tmp>, a random tmp segment may
# remain as '<tmp>/tmpAbC123/...'. Collapse that too so the result is
# stable/idempotent and reproducible. Same for Linux /tmp roots.
_TMP_AFTER_ROOT_RE = re.compile(r'<tmp>/tmp[^\s/\'"]*')
def _expand_roots(cands):
    out = []
    for r in cands:
        if not r:
            continue
        s = str(r)
        for form in (os.path.abspath(s), os.path.realpath(s)):
            if form and form not in out:
                out.append(form)
    return out
def normalize(text, roots=None):
    if not text:
        return text or ''
    # Generic tmp prefixes FIRST: replacing a known root such as
    # gettempdir() == '/tmp' first would corrupt '/tmp/tmpXYZ/good'
    # into '<tmp>/tmpXYZ/good' (random suffix left behind, not
    # idempotent, and '/private/tmp/...' into '/private<tmp>/...'),
    # so the generic pattern must consume the whole tmp segment
    # before any root replacement runs.
    text = _TMP_RE.sub('<tmp>', text)
    text = _WIN_TMP_RE.sub('<tmp>', text)
    cand = _expand_roots(list(roots or []) + [tempfile.gettempdir()])
    for root in sorted(set(cand), key=len, reverse=True):
        if root and root != os.sep:
            text = text.replace(root, '<tmp>')
    # Guards: root replacement can expose a fresh generic prefix or
    # leave '<tmp>/tmp<random>/...' behind (e.g. macOS $TMPDIR roots).
    # Normalise both so a second normalize() call is a no-op.
    text = _TMP_AFTER_ROOT_RE.sub('<tmp>', text)
    text = _WIN_TMP_RE.sub('<tmp>', text)
    return _TMP_RE.sub('<tmp>', text)
def _timeout(v):
    if not v:
        raise ValueError('--timeout requires a value')
    try:
        t = float(v)
    except ValueError:
        raise ValueError('bad --timeout: %r' % v)
    if t != t or t <= 0:
        raise ValueError('bad --timeout: %r' % v)
    return int(t) if t == int(t) else t
def _roots_for(folder, roots=None):
    out = list(roots or [])
    f = os.path.abspath(folder) if folder else ''
    # Ancestors of folder (e.g. temp root) and folder itself are known roots.
    # Include realpath ancestors too: a folder reached through a symlinked
    # temp dir (folder=/tmp/... but realpath=/private/tmp/...) must have
    # both spellings as roots, else the other spelling leaks into output.
    seen = []
    for start in (f, os.path.realpath(f) if f else ''):
        g = start
        while g and g != os.path.dirname(g):
            if g not in seen:
                seen.append(g)
            g = os.path.dirname(g)
    out.extend(seen)
    out.extend(_expand_roots([tempfile.gettempdir()]))
    return out
def run_folder(folder, timeout=120, roots=None):
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0 or timeout != timeout:
        raise ValueError('timeout must be a positive number')
    if not os.path.isdir(folder):
        raise ValueError('folder missing or not a directory: %s' % folder)
    entry = os.path.join(folder, TEST_NAME)
    if not os.path.isfile(entry):
        return {'exit_code': 1, 'output': '(missing self_test.py)\n', 'status': 'missing'}
    known = _roots_for(folder, roots)
    try:
        r = subprocess.run([sys.executable, TEST_NAME], cwd=folder, capture_output=True, text=True, timeout=timeout)
        return {'exit_code': r.returncode, 'output': normalize((r.stdout or '') + (r.stderr or ''), known), 'status': 'pass' if r.returncode == 0 else 'fail'}
    except subprocess.TimeoutExpired as ex:
        dec = lambda v: v.decode() if isinstance(v, bytes) else (v or '')
        out = normalize(dec(ex.stdout) + dec(ex.stderr), known) + '(timeout after %gs)\n' % timeout
        return {'exit_code': 1, 'output': out, 'status': 'timeout'}
def render(result, roots=None):
    out = normalize(result['output'] or '', roots)
    if out and not out.endswith('\n'):
        out += '\n'
    return ('# SELFTEST_OUTPUT\n\nCommand (run alone in this folder): `python3 self_test.py`\n'
            'Exit: %d\nStatus: %s\n\n' % (result['exit_code'], result['status']) + TICK3 + '\n' + out + TICK3 + '\n')
def parse(argv):
    folder = None; check = False; as_json = False; timeout = 120; i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--check': check = True; i += 1
        elif a == '--json': as_json = True; i += 1
        elif a == '--timeout':
            if i + 1 >= len(argv): raise ValueError('--timeout requires a value')
            timeout = _timeout(argv[i + 1]); i += 2
        elif a.startswith('--timeout='): timeout = _timeout(a[len('--timeout='):]); i += 1
        elif a.startswith('--check') and '=' in a: raise ValueError('--check takes no value')
        elif a.startswith('--json') and '=' in a: raise ValueError('--json takes no value')
        elif a.startswith('-'): raise ValueError('unknown argument: %r' % a)
        elif folder is None: folder = a; i += 1
        else: raise ValueError('extra argument: %r' % a)
    return folder, check, timeout, as_json
def default_folder():
    return os.path.dirname(os.path.abspath(__file__))
def _emit_json(folder, result, code, output_file, check, written):
    payload = {'folder': folder, 'exit_code': code, 'passed': code == 0, 'output_file': output_file, 'child_exit_code': result['exit_code'], 'status': result['status'], 'check': bool(check), 'written': bool(written)}
    sys.stdout.write(json.dumps(payload, sort_keys=True) + '\n')
def main(argv):
    try: folder, check, timeout, as_json = parse(argv[1:])
    except ValueError as e: sys.stderr.write(str(e) + '\n'); return 2
    folder = folder or default_folder()
    if not os.path.isdir(folder):
        sys.stderr.write('folder missing or not a directory: %s\n' % folder); return 2
    try: result = run_folder(folder, timeout=timeout)
    except (ValueError, OSError) as e: sys.stderr.write(str(e) + '\n'); return 2
    text = render(result, _roots_for(folder))
    out_path = os.path.join(folder, OUT_NAME)
    if check:
        try: current = open(out_path, encoding='utf-8').read()
        except OSError: current = None
        code = 0 if current == text else 1
        if as_json: _emit_json(folder, result, code, out_path, True, False)
        return code
    try:
        with open(out_path, 'w', encoding='utf-8') as fh: fh.write(text)
    except OSError as e: sys.stderr.write(str(e) + '\n'); return 2
    code = 0 if result['exit_code'] == 0 else 1
    if as_json: _emit_json(folder, result, code, out_path, False, True)
    else: sys.stdout.write(text)
    return code
if __name__ == '__main__':
    sys.exit(main(sys.argv))
