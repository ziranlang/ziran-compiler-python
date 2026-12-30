#!/usr/bin/env python3
"""Build the Python frontend archive using this compiler's exact shared headers."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent
COMPILER = ROOT.parents[1]
NAME = "python"
DISPLAY_NAME = "Python"
SOURCE_ENDINGS = (".py",)
CORE_CONTRACT = 2
MAKE_PREFIX = "PYTHON_FRONTEND"
ARCHIVE = "libziran-python.a"
UNITS = (
    "parser.c",
)
GUEST_SOURCES = ()
EXPORTS = ("python_language", "python_operator_guard")
# Python lowers to generated TypeScript source parsed by that package.
REQUIRES = ("typescript",)
PORTABLE_REQUIRES = REQUIRES
USES_TREE = True
USES_JVM = False
RECORD_PROVIDERS = (ROOT / "library_records.py",)


if __name__ == "__main__":
    tools = COMPILER / "tools/frontend_package.py"
    loader = {"__name__": "frontend_package", "__file__": str(tools)}
    exec(compile(tools.read_bytes(), str(tools), "exec"), loader)
    loader["package_main"](ROOT, __doc__)
