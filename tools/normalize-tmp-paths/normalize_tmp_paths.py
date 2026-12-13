#!/usr/bin/env python3
"""Normalise per-run temp paths in text/files to <tmp>.
Usage: python3 normalize_tmp_paths.py [--check] [--write] [--json] [--root PATH]... [FILE...]
No FILE: read stdin, write normalised text to stdout. With FILEs: print
normalised contents concatenated (unless --check/--write/--json).
--write: rewrite each FILE in place. --check: write/print nothing (except
--json), exit 1 if any file/stdin would change, 0 if already normalised.
--json: one-line JSON {checked,written,changed,files}; exit codes unchanged.
Bad args/missing file: exit 2, empty stdout, error on stderr.
Exit 0 ok/unchanged, 1 would-change (--check), 2 bad args/missing file.
Library: normalize(text, roots=None). Stdlib only, no network.

normalize() replaces known roots first (in abspath and realpath forms,
so symlinked temp layouts normalise), at path boundaries only, then
consumes generic tmp prefixes (/tmp/tmp*, /private/tmp/tmp*,
/var/tmp/tmp*, macOS /var/folders/.../T/tmp* with any number of
segments between folders/ and /T/, Windows ...\\Temp\\tmp*), then
collapses leftover <tmp>/tmp* segments. Idempotent."""
import json, os, re, sys, tempfile
_POSIX_RE = re.compile(r"(?:/private)?/(?:var/)?tmp/tmp[^\s/'\"]*|(?:/private)?/var/folders/[^\s'\"]*?/T/tmp[^\s/'\"]*")
_WIN_RE = re.compile(r"(?:[A-Za-z]:\\(?:[^\\\s/'\"]+\\)*?)?Temp\\tmp[^\\\s/'\"]*", re.IGNORECASE)
_AFTER_RE = re.compile(r"<tmp>[/\\]tmp[^\s/'\"]*")
def _expand(cands):
    out = []
    for r in cands:
        if not r:
            continue
        for form in (os.path.abspath(str(r)), os.path.realpath(str(r))):
            if form and form not in out:
                out.append(form)
    return out
def _replace_root(text, root):
    # Boundary-aware: do not replace a root that is merely a prefix of
    # a longer name (e.g. '/tmp' in '<tmp>/tmpAbC' or '/tmpXYZ'), nor a
    # root occurring mid-path (e.g. '/tmp' inside '/private/tmp/...').
    pat = re.compile(r'(?<![A-Za-z0-9_/\\.\-])' + re.escape(root) + r'(?![A-Za-z0-9_.\-])')
    return pat.sub('<tmp>', text)
def normalize(text, roots=None):
    if not text:
        return text or ''
    cand = sorted(set(_expand(list(roots or []) + [tempfile.gettempdir()])), key=len, reverse=True)
    for _ in range(2):
        prev = text
        for root in cand:
            if root and root != os.sep:
                text = _replace_root(text, root)
                alt = root.replace(os.sep, '\\') if os.sep == '/' else root
                if alt != root:
                    text = _replace_root(text, alt)
        text = _POSIX_RE.sub('<tmp>', text)
        text = _WIN_RE.sub('<tmp>', text)
        text = _AFTER_RE.sub('<tmp>', text)
        text = _POSIX_RE.sub('<tmp>', text)
        text = _WIN_RE.sub('<tmp>', text)
        if text == prev:
            break
    return text
def parse(argv):
    files = []; roots = []; check = False; write = False; as_json = False; i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--check': check = True; i += 1
        elif a == '--write': write = True; i += 1
        elif a == '--json': as_json = True; i += 1
        elif a == '--root':
            if i + 1 >= len(argv): raise ValueError('--root requires a value')
            roots.append(argv[i+1]); i += 2
        elif a.startswith('--root='):
            v = a[len('--root='):]
            if not v: raise ValueError('--root requires a value')
            roots.append(v); i += 1
        elif a.startswith('--check=') or a.startswith('--write=') or a.startswith('--json='):
            raise ValueError('%s takes no value' % a.split('=')[0])
        elif a.startswith('-') and a != '-': raise ValueError('unknown argument: %r' % a)
        else: files.append(a); i += 1
    if check and write: raise ValueError('--check and --write are incompatible')
    return files, roots, check, write, as_json
def main(argv):
    try: files, roots, check, write, as_json = parse(argv[1:])
    except ValueError as e: sys.stderr.write(str(e) + '\n'); return 2
    if write and not files:
        sys.stderr.write('--write requires at least one FILE\n'); return 2
    texts = []
    if files:
        for p in files:
            if not os.path.isfile(p):
                sys.stderr.write('file missing or not a regular file: %s\n' % p); return 2
            try: texts.append((p, open(p, encoding='utf-8').read()))
            except OSError as e: sys.stderr.write(str(e) + '\n'); return 2
    else:
        texts.append(('-', sys.stdin.read()))
    norm = [(p, t, normalize(t, roots)) for p, t in texts]
    changed = [p for p, t, nt in norm if t != nt]
    if write:
        for p, t, nt in norm:
            try: open(p, 'w', encoding='utf-8').write(nt)
            except OSError as e: sys.stderr.write(str(e) + '\n'); return 2
    code = 1 if (check and changed) else 0
    if as_json:
        payload = {'checked': bool(check), 'written': bool(write), 'changed': changed, 'files': [p for p, _, _ in norm]}
        sys.stdout.write(json.dumps(payload, sort_keys=True) + '\n')
    elif not check and not write:
        for _, _, nt in norm: sys.stdout.write(nt)
    return code
if __name__ == '__main__':
    sys.exit(main(sys.argv))
