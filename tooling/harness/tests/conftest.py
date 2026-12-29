"""pytest configuration shared by every stage test. You don't need to edit this."""

import sys
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
ROOT = TESTS_DIR.parent

# Make `import harness` (and course helper modules) work from any test file,
# and make `import app` resolve to *your* code.
for p in (str(TESTS_DIR), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)
