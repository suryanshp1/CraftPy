"""Stage 69 — Variable Redeclaration (resolving-binding)."""
from lox_helpers import expect_run, expect_run_error


def test_local_redeclaration_error():
    expect_run_error('{\n  var a = "first";\n  var a = "second";\n}', 65, "already a variable")
    expect_run('var a = 1;\nvar a = 2;\nprint a;', ["2"])
