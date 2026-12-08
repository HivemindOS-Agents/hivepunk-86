#!/usr/bin/env python3
"""Folder-local self-test for rfc-v7-hive-lite. No network.

Run alone from this folder: python3 self_test.py
Parses RFC_V7_NON_CLI_BACKENDS.md structurally: required
sections, source link, hive-lite naming, and the numbered
open-question list, compared against EXPECTED_QUESTIONS.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DOC = os.path.join(HERE, "RFC_V7_NON_CLI_BACKENDS.md")
SOURCE = "https://github.com/hivecommons/hive/issues/18464"

EXPECTED_QUESTIONS = [
    "What is the exact interface between Hive as tool host",
    "How does Hive discover that a tool is available via a non-CLI backend",
    "What does hive-lite coordinate, exactly",
    "How is \"zero-cost\" defined and enforced for hive-lite",
    "How are errors, timeouts and partial results reported",
    "How are permissions and trust handled for tools hosted by Hive",
    "What is the migration path",
    "How are the backends versioned together",
]

fails = []
n = 0


def check(name, cond):
    global n
    n += 1
    if cond:
        print("ok %d. %s" % (n, name))
    else:
        print("FAIL %d. %s" % (n, name))
        fails.append(name)


def extract_open_questions(text):
    marker = "## Open design questions"
    if marker not in text:
        raise ValueError("missing open questions section")
    section = text.split(marker, 1)[1]
    end = section.find("\n## ")
    if end != -1:
        section = section[:end]
    lines = [ln.strip() for ln in section.splitlines() if re.match(r"^\d+\.\s", ln.strip())]
    nums = [int(re.match(r"^(\d+)\.", ln).group(1)) for ln in lines]
    if nums != list(range(1, len(lines) + 1)):
        raise ValueError("open questions not numbered sequentially from 1")
    return lines


def validate_document(text):
    if SOURCE not in text:
        raise ValueError("source ask link missing")
    for heading in ("## Proposed model, in brief", "## Open design questions"):
        if heading not in text:
            raise ValueError("missing section: %s" % heading)
    if "hive-lite" not in text:
        raise ValueError("document does not name hive-lite")
    if "Hive as tool host" not in text:
        raise ValueError("document does not name Hive as tool host")
    if "UNVERIFIED" not in text:
        raise ValueError("document does not flag unverified status")
    questions = extract_open_questions(text)
    if len(questions) != len(EXPECTED_QUESTIONS):
        raise ValueError("expected %d open questions, got %d" % (len(EXPECTED_QUESTIONS), len(questions)))
    for got, want in zip(questions, EXPECTED_QUESTIONS):
        if want not in got:
            raise ValueError("open question mismatch: %r does not contain %r" % (got, want))
    return questions


def raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


check("document exists", os.path.isfile(DOC))
text = ""
if os.path.isfile(DOC):
    with open(DOC, encoding="utf-8") as fh:
        text = fh.read()
check("document non-empty", len(text) > 500)
check("source link present", SOURCE in text)
check("names hive-lite", "hive-lite" in text)
check("names Hive as tool host", "Hive as tool host" in text)
check("flags unverified", "UNVERIFIED" in text)
check("has proposed model section", "## Proposed model, in brief" in text)
check("has open questions section", "## Open design questions" in text)
try:
    questions = validate_document(text)
    check("validate_document passes on real document", len(questions) == 8)
except ValueError as exc:
    check("validate_document passes on real document (%s)" % exc, False)

# Negative cases: the validator must reject damaged documents.
check("rejects missing hive-lite", raises(lambda: validate_document(text.replace("hive-lite", "hive"))))
check("rejects missing source link", raises(lambda: validate_document(text.replace(SOURCE, "https://example.invalid/"))))
check("rejects missing section", raises(lambda: validate_document(text.replace("## Open design questions", "## Questions"))))
check("rejects truncated question list", raises(lambda: validate_document(re.sub(r"8\. How are the backends.*\n", "", text))))
check("rejects renumbered questions", raises(lambda: validate_document(re.sub(r"^2\. How does Hive", "9. How does Hive", text, flags=re.M))))
check("rejects missing unverified flag", raises(lambda: validate_document(text.replace("UNVERIFIED", "checked"))))
# Parser-level checks on synthetic input.
synth = "## Open design questions\n\n1. Alpha?\n2. Beta?\n\n## Next\n"
check("extract synthetic questions", extract_open_questions(synth) == ["1. Alpha?", "2. Beta?"])
check("extract rejects no section", raises(lambda: extract_open_questions("no sections here")))
check("extract rejects gap numbering", raises(lambda: extract_open_questions("## Open design questions\n\n1. A?\n3. B?\n")))

if fails:
    print("FAILED: %s" % ", ".join(fails))
    sys.exit(1)
print("all checks passed")
