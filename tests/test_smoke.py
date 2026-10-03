import importlib
import sys


def test_package_imports():
    # Imported here, not at the top of the file. A failed top-level import is a
    # collection error that skips every test in this file, including the
    # Python-version check below that would explain why the import failed.
    package = importlib.import_module("onebigmap")
    assert package.__doc__


def test_runs_on_the_pinned_python():
    assert sys.version_info[:2] == (3, 14)
