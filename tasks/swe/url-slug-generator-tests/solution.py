"""Reference solution: write tests/test_slugify.py.

This file IS the solution — it produces the test suite that the grader
will run with pytest.

Runs with cwd = task_root/output/.
Reads inputs from ../environment/data/.
Writes outputs as bare names (landing in output/).
"""
import os

test_source = '''
"""Comprehensive pytest test suite for src/slugify.py."""
import sys
import os
import re
import pytest

# Make sure src/ is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'environment', 'data', 'src'))
from slugify import slugify

# ---------------------------------------------------------------------------
# Step 2 – simple named tests
# ---------------------------------------------------------------------------

def test_basic_two_words():
    assert slugify("Hello World") == "hello-world"


def test_lowercase_conversion():
    assert slugify("UPPER CASE") == "upper-case"


def test_strips_leading_trailing_whitespace():
    assert slugify("  spaces  ") == "spaces"


def test_empty_string_returns_empty():
    assert slugify("") == ""


def test_all_punctuation_returns_empty():
    assert slugify("!!! ??? ###") == ""


def test_numbers_preserved():
    assert slugify("Python 3 10") == "python-3-10"


def test_already_a_slug_is_unchanged():
    result = slugify("already-a-slug")
    assert result == "already-a-slug"


def test_idempotence_basic():
    s = "Hello, World! This is a Test."
    once = slugify(s)
    twice = slugify(once)
    assert once == twice


# ---------------------------------------------------------------------------
# Step 4 – parametrize unicode inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text,expected", [
    pytest.param("caf\\u00e9",     "cafe",     id="acute-e"),
    pytest.param("na\\u00efve",    "naive",    id="umlaut-i"),
    pytest.param("\\u00fcber",     "uber",     id="umlaut-u"),
    pytest.param("se\\u00f1or",    "senor",    id="tilde-n"),
    pytest.param("\\u00c5ngstr\\u00f6m", "angstrom", id="angstrom"),
    pytest.param("r\\u00e9sum\\u00e9",   "resume",   id="resume"),
    pytest.param("\\u00d1o\\u00f1o",     "nono",     id="tilde-n-upper"),
])
def test_unicode_normalisation(text, expected):
    assert slugify(text) == expected


# ---------------------------------------------------------------------------
# Parametrize whitespace / punctuation variations
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text,expected", [
    pytest.param("one  two",        "one-two",        id="double-space"),
    pytest.param("tab\\there",       "tab-here",       id="tab"),
    pytest.param("newline\\nhere",   "newline-here",   id="newline-literal"),
    pytest.param("a,b,c",           "a-b-c",          id="commas"),
    pytest.param("hello...world",   "hello-world",    id="ellipsis"),
    pytest.param("it\'s alive!",    "it-s-alive",     id="apostrophe"),
    pytest.param("100%",            "100",            id="percent"),
])
def test_whitespace_and_punctuation(text, expected):
    assert slugify(text) == expected


# ---------------------------------------------------------------------------
# Parametrize separator
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("separator,expected", [
    pytest.param("_",  "hello_world", id="underscore"),
    pytest.param(".",  "hello.world", id="dot"),
    pytest.param("--", "hello--world", id="double-dash"),
    pytest.param("",   "helloworld",  id="empty-sep"),
])
def test_custom_separator(separator, expected):
    assert slugify("Hello World", separator=separator) == expected


# ---------------------------------------------------------------------------
# Parametrize max_length
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("text,max_length,expected", [
    pytest.param("hello world foo bar", 11, "hello-world", id="trim-at-boundary"),
    pytest.param("hello world",         5,  "hello",       id="single-word"),
    pytest.param("hi",                  10, "hi",          id="shorter-than-max"),
    pytest.param("hello world",         0,  "",            id="zero-max"),
    pytest.param("a b c d e",           3,  "a-b",         id="short-words"),
])
def test_max_length(text, max_length, expected):
    result = slugify(text, max_length=max_length)
    assert result == expected
    if max_length is not None:
        assert len(result) <= max_length


def test_max_length_result_never_exceeds_limit():
    text = "the quick brown fox jumps over the lazy dog"
    for limit in range(0, 30):
        result = slugify(text, max_length=limit)
        assert len(result) <= limit, f"limit={limit}, got {result!r} (len={len(result)})"


# ---------------------------------------------------------------------------
# TypeError for non-string input
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad_input", [
    pytest.param(123,        id="int"),
    pytest.param(3.14,       id="float"),
    pytest.param(None,       id="none"),
    pytest.param(["hello"],  id="list"),
    pytest.param({"a": 1},  id="dict"),
    pytest.param(b"bytes",   id="bytes"),
])
def test_non_string_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        slugify(bad_input)


# ---------------------------------------------------------------------------
# Step 6 – property-based tests with hypothesis
# ---------------------------------------------------------------------------

from hypothesis import given, strategies as st, settings

@given(st.text())
@settings(max_examples=200, deadline=None)
def test_idempotence_property(text):
    """slugify(slugify(x)) == slugify(x) for all strings."""
    once = slugify(text)
    twice = slugify(once)
    assert once == twice


@given(st.text())
@settings(max_examples=200, deadline=None)
def test_output_charset_invariant(text):
    """Output contains only [a-z0-9] and the default separator."""
    result = slugify(text)
    assert re.fullmatch(r"[a-z0-9\\-]*", result) is not None, (
        f"Invalid chars in slug: {result!r}"
    )


@given(st.text(), st.integers(min_value=0, max_value=50))
@settings(max_examples=200, deadline=None)
def test_max_length_never_exceeded(text, limit):
    """len(slugify(text, max_length=limit)) <= limit always."""
    result = slugify(text, max_length=limit)
    assert len(result) <= limit


@given(st.text())
@settings(max_examples=100, deadline=None)
def test_never_raises_on_valid_string(text):
    """slugify must not raise any exception for valid string input."""
    try:
        slugify(text)
    except TypeError:
        pytest.fail("TypeError raised for a str input")
'''

with open('test_slugify.py', 'w') as f:
    f.write(test_source)

print('Written: test_slugify.py')
