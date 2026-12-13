#!/usr/bin/env python3
"""Scan text/files for per-run temp-path leaks.
Usage: python3 temp_path_scan.py [--json] [--root PATH]... [FILE...]
No FILE: read stdin. Prints one line per leak: SOURCE:LINE: MATCH
--json: one-line JSON {checked,leaks:[{source,line,text}],count,files}
Exit 0 no leaks, 1 leaks found, 2 bad args/missing file (empty stdout).
Patterns: /tmp/tmp*, /private/tmp/tmp*, /var/tmp/tmp*, macOS
/var/folders/.../T/tmp* (any segments), Windows ...\\Temp\\tmp*.
Also flags leftover <tmp>/tmp* segments. Stdlib only, no network.
Library: scan_text(text, source), parse(argv)."""
import json, os, re, sys, tempfile
_PATTERNS = [
    re.compile(r"(?:/private)?/(?:var/)?tmp/tmp[^\s/'\"]*|(?:/private)?/var/folders/[^\s'\"]*?/T/tmp[^\s/'\"]*"),
    re.compile(r"(?:[A-Za-z]:\\(?:[^\\\s/'\"]+\\)*?)?Temp\\tmp[^\\\s/'\"]*", re.IGNORECASE),
    re.compile(r"<tmp>[/\\]tmp[^\s/'\"]*"),
]
def _root_patterns(roots):
    pats = []
    seen = []
    for r in list(roots or []) + [tempfile.gettempdir()]:
        if not r:
            continue
        for form in (os.path.abspath(str(r)), os.path.realpath(str(r))):
            if form and form not in seen and form != os.sep:
                seen.append(form)
                pats.append(re.compile(r'(?<![A-Za-z0-9_/\\.\-])' + re.escape(form) + r'/tmp[^\s/\'\"]*'))
    return pats
def scan_text(text, source='-', roots=None):
    pats = _root_patterns(roots) + _PATTERNS
    leaks = []
    for lineno, line in enumerate((text or '').splitlines(), 1):
        found = []
        for pat in pats:
            for m in pat.finditer(line):
                if m.group(0) not in found:
                    found.append(m.group(0))
        # De-duplicate overlapping hits: keep longest, drop contained.
        found = [f for f in found if not any(f != g and f in g for g in found)]
        for hit in sorted(found):
            leaks.append({'source': source, 'line': lineno, 'text': hit})
    return leaks
def parse(argv):
    files = []; roots = []; as_json = False; i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--json':
            as_json = True; i += 1
        elif a == '--root':
            if i + 1 >= len(argv): raise ValueError('--root requires a value')
            roots.append(argv[i+1]); i += 2
        elif a.startswith('--root='):
            v = a[len('--root='):]
            if not v: raise ValueError('--root requires a value')
            roots.append(v); i += 1
        elif a.startswith('--json='):
            raise ValueError('--json takes no value')
        elif a.startswith('-') and a != '-':
            raise ValueError('unknown argument: %r' % a)
        else:
            files.append(a); i += 1
    return files, roots, as_json
def main(argv):
    try: files, roots, as_json = parse(argv[1:])
    except ValueError as e:
        sys.stderr.write(str(e) + '\n'); return 2
    texts = []
    if files:
        for p in files:
            if not os.path.isfile(p):
                sys.stderr.write('file missing or not a regular file: %s\n' % p); return 2
            try: texts.append((p, open(p, encoding='utf-8').read()))
            except OSError as e:
                sys.stderr.write(str(e) + '\n'); return 2
    else:
        texts.append(('-', sys.stdin.read()))
    leaks = []
    for src, txt in texts:
        leaks.extend(scan_text(txt, src, roots))
    if as_json:
        payload = {'checked': not files, 'leaks': leaks, 'count': len(leaks), 'files': [p for p, _ in texts]}
        sys.stdout.write(json.dumps(payload, sort_keys=True) + '\n')
    else:
        for lk in leaks:
            sys.stdout.write('%s:%d: %s\n' % (lk['source'], lk['line'], lk['text']))
    return 1 if leaks else 0
if __name__ == '__main__':
    sys.exit(main(sys.argv))
