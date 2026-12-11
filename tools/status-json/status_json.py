#!/usr/bin/env python3
"""Status note (JSON) for a tools/ tree.
Usage: python3 status_json.py [ROOT] [--strict] [--run-self-tests] [--json] [--quiet] [--timeout SECONDS]
Default ROOT is the parent tools dir of this file's folder.
Plain mode prints one line per child folder (status-note format).
--json prints one JSON object: {root, ok, exit_code, strict,
run_self_tests, quiet, tools:[{name,path,status,has_self_test,
readme_mentions_self_test,flags,returncode}],
summary:{total,pass,fail,failing,missing,timeout,strict_ok,run_ok,ok}}.
In --run-self-tests mode each tool status is pass/fail/missing/
timeout (failing counts fail-status tools); in scan/strict mode
status is pass (self_test.py present and mentioned in README),
fail (present but not mentioned), or missing (no self_test.py).
--quiet suppresses stdout only on success (exit 0, plain or
--json); failures still emit their normal output (exit 1).
Plain scan (without --strict/--run-self-tests) is exit 0 / ok=true
even when some statuses are missing/fail; so --quiet --json on a
plain mixed scan is silent exit 0. Only --strict or
--run-self-tests failures make a mixed tree exit 1, and then
--quiet --json still emits the parseable JSON object.
Exit 0 normally/strict-ok/vacuous-empty, or run mode only when at
least one test ran and all pass. Exit 1 on strict failure, on
missing/timeout/non-zero child test, and in --run-self-tests mode
on an empty or missing tree. Exit 2 on bad args or (without
--run-self-tests) a missing/non-directory root. Bad args and
missing-root errors always have empty stdout, even with --json
(error on stderr; the exit_code field is in the JSON object only
when stdout is emitted). Stdlib only, no network, stdin never read.
Library: scan(root), strict_failures(entries), strict_ok(entries),
run_self_tests(root_or_entries, timeout, executable),
run_self_tests_ok(results), summarise(...), parse(argv) ->
(root_or_None, strict, run_self_tests_flag, as_json, timeout, quiet)."""
import json, os, subprocess, sys

def default_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def scan(root):
    entries = []
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        if not os.path.isdir(path):
            continue
        has = os.path.isfile(os.path.join(path, 'self_test.py'))
        flags = []
        if not has:
            flags.append('missing_self_test')
        readme = os.path.join(path, 'README.md')
        mentioned = False
        if os.path.isfile(readme):
            try:
                with open(readme, encoding='utf-8', errors='replace') as f:
                    mentioned = 'self_test.py' in f.read()
            except OSError:
                mentioned = False
        if has and not mentioned:
            flags.append('self_test_not_mentioned_in_readme')
        if not has:
            status = 'missing'
        elif flags:
            status = 'fail'
        else:
            status = 'pass'
        entries.append({'name': name, 'path': path, 'status': status,
                        'has_self_test': has,
                        'readme_mentions_self_test': mentioned,
                        'flags': flags, 'returncode': None})
    return entries

def strict_failures(entries):
    return [e['name'] for e in entries
            if not e.get('has_self_test')
            or 'self_test_not_mentioned_in_readme' in e.get('flags', [])]

def strict_ok(entries):
    return not strict_failures(entries)

def format_entries(entries):
    lines = []
    for e in entries:
        st = ','.join(e['flags']) if e.get('flags') else 'ok'
        lines.append('%s: %s' % (e['name'], st))
    return '\n'.join(lines) + ('\n' if lines else '')

def run_self_tests(root_or_entries, timeout=120, executable=None):
    """Run each child's self_test.py alone inside its folder.
    Returns [{name,path,status:pass/fail/missing/timeout,returncode,
    stdout,stderr}]. Never raises for a child failure."""
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError('timeout must be a positive number')
    entries = scan(os.fspath(root_or_entries)) if isinstance(root_or_entries, (str, os.PathLike)) else list(root_or_entries)
    exe = executable or sys.executable
    results = []
    for e in entries:
        path = e.get('path') or e.get('name')
        name = e.get('name') or os.path.basename(os.path.abspath(path))
        if not os.path.isfile(os.path.join(path, 'self_test.py')):
            results.append({'name': name, 'path': path, 'status': 'missing',
                            'returncode': None, 'stdout': '', 'stderr': ''})
            continue
        try:
            r = subprocess.run([exe, 'self_test.py'], cwd=path, capture_output=True, text=True, timeout=timeout)
            results.append({'name': name, 'path': path,
                            'status': 'pass' if r.returncode == 0 else 'fail',
                            'returncode': r.returncode, 'stdout': r.stdout, 'stderr': r.stderr})
        except subprocess.TimeoutExpired as ex:
            dec = lambda v: v.decode() if isinstance(v, bytes) else (v or '')
            results.append({'name': name, 'path': path, 'status': 'timeout',
                            'returncode': None, 'stdout': dec(ex.stdout), 'stderr': dec(ex.stderr)})
    return results

def run_self_tests_ok(results):
    results = list(results)
    return bool(results) and all(r.get('status') == 'pass' for r in results)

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

def parse(argv):
    root = None; strict = False; run = False; as_json = False; quiet = False; timeout = 120; i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--strict':
            strict = True; i += 1
        elif a == '--run-self-tests':
            run = True; i += 1
        elif a == '--json':
            as_json = True; i += 1
        elif a == '--quiet':
            quiet = True; i += 1
        elif a == '--timeout':
            if i + 1 >= len(argv): raise ValueError('--timeout requires a value')
            timeout = _timeout(argv[i+1]); i += 2
        elif a.startswith('--timeout='):
            timeout = _timeout(a[len('--timeout='):]); i += 1
        elif a.startswith('--strict=') or a.startswith('--run-self-tests=') or a.startswith('--json=') or a.startswith('--quiet='):
            raise ValueError('%s takes no value' % a.split('=', 1)[0])
        elif a.startswith('-'):
            raise ValueError('unknown argument: %r' % a)
        elif root is None:
            root = a; i += 1
        else:
            raise ValueError('extra argument: %r' % a)
    return root, strict, run, as_json, timeout, quiet

def summarise(entries, results, strict, run):
    tools = []
    by_name = {r['name']: r for r in results} if results is not None else {}
    for e in entries:
        if results is not None:
            r = by_name.get(e['name'], {})
            status = r.get('status', e.get('status', 'missing'))
            rc = r.get('returncode')
        else:
            status = e.get('status', 'pass' if not e.get('flags') else 'fail')
            rc = None
        tools.append({'name': e['name'], 'path': e.get('path'), 'status': status,
                      'has_self_test': bool(e.get('has_self_test')),
                      'readme_mentions_self_test': bool(e.get('readme_mentions_self_test')),
                      'flags': list(e.get('flags', [])), 'returncode': rc})
    counts = {'pass': 0, 'fail': 0, 'missing': 0, 'timeout': 0}
    for t in tools:
        if t['status'] in counts: counts[t['status']] += 1
    s_ok = strict_ok(entries)
    r_ok = run_self_tests_ok(results) if results is not None else None
    ok = True
    if strict and not s_ok: ok = False
    if run and not r_ok: ok = False
    summary = {'total': len(tools), 'pass': counts['pass'],
               'fail': counts['fail'], 'failing': counts['fail'] + counts['timeout'] + counts['missing'] if run else counts['fail'] + counts['missing'],
               'missing': counts['missing'], 'timeout': counts['timeout'],
               'strict_ok': s_ok, 'run_ok': r_ok, 'ok': ok}
    return tools, summary

def main(argv):
    try:
        root, strict, run, as_json, timeout, quiet = parse(argv[1:])
    except ValueError as e:
        sys.stderr.write(str(e) + '\n'); return 2
    root = root or default_root()
    if not os.path.isdir(root):
        sys.stderr.write('root missing or not a directory: %s\n' % root)
        return 1 if run else 2
    try:
        entries = scan(root)
    except OSError as e:
        sys.stderr.write(str(e) + '\n'); return 1 if run else 2
    results = run_self_tests(entries, timeout=timeout) if run else None
    tools, summary = summarise(entries, results, strict, run)
    ok = summary['ok']
    code = 0 if ok else 1
    # FAIL 57 gate: --quiet suppresses ONLY success (exit 0).
    # A mixed tree under --strict/--run-self-tests is exit 1, so
    # --quiet --json must still emit the parseable JSON object
    # (and --quiet plain must emit plain lines). Bad-args exits
    # above return 2 before any stdout, unchanged.
    if quiet and code == 0:
        pass
    elif as_json:
        payload = {'root': root, 'ok': ok, 'exit_code': code,
                   'strict': strict, 'run_self_tests': run, 'quiet': quiet,
                   'tools': tools, 'summary': summary}
        sys.stdout.write(json.dumps(payload, sort_keys=True) + '\n')
    else:
        out = format_entries(entries)
        if run:
            for r in results:
                out += '%s: self_test=%s%s\n' % (r['name'], r['status'], '' if r['returncode'] is None else ' exit=%d' % r['returncode'])
        sys.stdout.write(out)
    return code

if __name__ == '__main__':
    sys.exit(main(sys.argv))
