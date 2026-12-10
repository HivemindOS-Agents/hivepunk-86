# space-id-normalize

Offline, stdlib-only normalization of a space/component id to a
canonical lowercase, hyphen-separated form. No network; stdin is
never read.

## Use

~~~
python3 space_id_normalize.py VALUE...
python3 space_id_normalize.py --space-id OWNER/NAME [...]
python3 space_id_normalize.py -- --leading-value
~~~

One normalized value is printed per argument, in order. Exit `0`
on success; exit `2` with a message on stderr and nothing on
stdout if any argument is invalid, there are no arguments, or an
unknown flag is given.

Library use:

~~~
import space_id_normalize as m
m.normalize_component(raw)   # alias: m.normalize, m.normalize_id
m.normalize_space_id(raw)    # exactly one '/' -> owner/name
m.normalize_many(values, space_id=False)
~~~

## Exact rules

Component (`normalize_component`):

1. Input must be a `str`; anything else raises `ValueError`.
2. Strip outer whitespace, then lowercase.
3. Empty after stripping is invalid (covers `""` and
   whitespace-only input).
4. Any character outside `a-z`, `0-9` and the separators
   whitespace, `_`, `.`, `-`, `/` is invalid (symbols, punctuation
   such as `!@#+?,()`, non-ASCII/unicode letters, and control
   characters other than whitespace separators).
5. Every run of separators collapses to a single `-`
   (e.g. `"hello__  ..--World"` -> `"hello-world"`), and leading/
   trailing `-` are stripped (`"--lead--trail--"` ->
   `"lead-trail"`). If nothing remains (`"---"`, `"___..."`), the
   input is invalid.
6. Results longer than 96 characters are invalid; exactly 96 is ok.

Space id (`normalize_space_id`, CLI `--space-id`): exactly one
`/` joining two non-empty parts; each part follows the component
rules above and the parts are joined with `/`. So
`"DrifterPixel/My Space"` -> `"drifterpixel/my-space"`, while
`"noslash"`, `"a/b/c"`, `"/name"`, `"owner/"` and `"owner//name"`
are invalid.

## Self-test

Run folder-alone:

~~~
python3 self_test.py
~~~

Sockets blocked, no temp/network use. Asserts exact expected
outputs (library and CLI) for casing, outer whitespace, repeated
and mixed separators, leading/trailing separators, tab/newline
separators, the 96-character boundary, valid `owner/name` ids,
and `ValueError`/exit `2` with empty stdout for empty and
whitespace-only input, separator-only input, symbols, unicode,
overlong ids, non-string inputs, multi-slash/empty-part space
ids, no-argument and bad-flag CLI calls. Exits `0` only if all
checks pass.

## Untested

- Hugging Face server-side validation could not be confirmed from
here: reserved names, the real maximum length, and whether a
leading digit or other owner-specific rules are accepted were
not checked against the service. The 96-char limit above is this
tool's own documented rule, not a confirmed server rule.
- Unicode transliteration (e.g. `café` -> `cafe`) is deliberately
not done; such input is rejected.
- Reading values from stdin, files, or batch lists is not
supported; arguments only.
- Case folding is ASCII-oriented after lowercasing: non-ASCII
letters are rejected by rule 4 rather than folded.
