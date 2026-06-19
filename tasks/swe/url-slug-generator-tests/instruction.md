# URL Slug Generator Test Suite

## Problem Statement

You are given a pre-built Python library located at `environment/data/src/slugify.py` that exposes a single function:

```
slugify(text, max_length=None, separator='-')
```

This function converts arbitrary strings into URL-safe slugs. Your task is to write a **comprehensive pytest test suite** in `tests/test_slugify.py` that thoroughly verifies the library's behaviour.

## Contract / Observable Behaviour

The `slugify` function must satisfy all of the following:

1. **Basic conversion** — ASCII letters and digits are preserved (lowercased); spaces become the separator.
2. **Punctuation removal** — Characters that are not alphanumeric or the separator are stripped.
3. **Unicode normalisation** — Accented characters are transliterated to their ASCII base (e.g. `é` → `e`, `ñ` → `n`, `ü` → `u`).
4. **Separator customisation** — The `separator` keyword argument replaces the default `-` with any string.
5. **Length limiting** — When `max_length` is given, the returned slug is at most that many characters long and is not truncated mid-word (it is trimmed at a word boundary).
6. **Edge cases** — Empty string input returns an empty string. Strings that consist entirely of non-slug characters return an empty string.
7. **Idempotence** — Applying `slugify` twice with the same arguments produces the same result as applying it once.
8. **Type safety** — Passing a non-string as `text` raises `TypeError`.

## What to Build

Write `tests/test_slugify.py` containing:

- At least **15 distinct test functions** (or parametrized groups that together cover at least 15 cases).
- Tests for every contract point listed above.
- Parametrized tests that sweep unicode inputs, whitespace variations, separator choices, and `max_length` values.
- At least one property-based test (using `hypothesis`) asserting idempotence and/or the character-set invariant (the slug contains only `[a-z0-9]` plus the separator).
- At least one test asserting that a `TypeError` is raised for non-string input.

## Input / Output

- **Input**: the `environment/data/src/slugify.py` file (already present on disk).
- **Output**: `tests/test_slugify.py` — a pytest-runnable test file.

The grader will run `pytest tests/test_slugify.py -v` and expect all tests to pass.

## Constraints

- Do **not** modify `environment/data/src/slugify.py`.
- Your test file must be self-contained and importable by pytest without any additional setup.
- Use only the Python standard library plus `pytest` and `hypothesis`.
