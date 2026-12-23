"""Run focused or full tests with a stdout log suitable for PowerShell."""
import argparse
import sys
import unittest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("suite", choices=["aggregation", "ingest", "all"], default="all", nargs="?")
    args = parser.parse_args()
    loader = unittest.defaultTestLoader
    if args.suite == "all":
        suite = loader.discover("tests")
    else:
        suite = loader.loadTestsFromName("tests.test_" + args.suite)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
