#!/usr/bin/env python3
"""Generate input files for the URL slug generator test suite task.

Writes all generated files directly to environment/data/.
"""
import os
from pathlib import Path

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

# Create src/ and tests/ directories in environment/data/
(_ENV_DATA / "src").mkdir(exist_ok=True)
(_ENV_DATA / "tests").mkdir(exist_ok=True)

slugify_src = '''
import unicodedata
import re


def slugify(text, max_length=None, separator='-'):
    """Convert *text* to a URL-safe slug.

    Parameters
    ----------
    text : str
        The input string to slugify.
    max_length : int or None
        If given, the slug is truncated to at most this many characters
        at a word boundary (i.e. the last separator-delimited word that
        would cause the length to exceed max_length is dropped).
    separator : str
        Character(s) used to join slug words. Defaults to ``'-'``.

    Returns
    -------
    str
        The slugified string.

    Raises
    ------
    TypeError
        If *text* is not a ``str``.
    """
    if not isinstance(text, str):
        raise TypeError(f"slugify() expects a str, got {type(text).__name__!r}")

    # Unicode normalisation: decompose then drop non-ASCII combining chars
    text = unicodedata.normalize('NFKD', text)
    text = text.encode('ascii', 'ignore').decode('ascii')

    # Lower-case
    text = text.lower()

    # Replace any run of non-alphanumeric characters with a single space
    text = re.sub(r'[^a-z0-9]+', ' ', text)

    # Split into words and rejoin with separator
    words = text.strip().split()

    if max_length is not None and max_length >= 0:
        # Greedily include words until max_length would be exceeded
        result_words = []
        current_len = 0
        sep_len = len(separator)
        for word in words:
            if result_words:
                needed = sep_len + len(word)
            else:
                needed = len(word)
            if current_len + needed <= max_length:
                result_words.append(word)
                current_len += needed
            else:
                break
        return separator.join(result_words)

    return separator.join(words)
'''

with open(_ENV_DATA / "src" / "slugify.py", 'w') as f:
    f.write(slugify_src)

# Create __init__.py files so src and tests are importable
with open(_ENV_DATA / "src" / "__init__.py", 'w') as f:
    f.write('')

with open(_ENV_DATA / "tests" / "__init__.py", 'w') as f:
    f.write('')

print('Created: environment/data/src/slugify.py')
print('Created: environment/data/src/__init__.py')
print('Created: environment/data/tests/__init__.py')
