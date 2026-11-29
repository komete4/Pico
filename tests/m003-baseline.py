#!/usr/bin/env python3
"""Reproduce the exact M003 metadata regression and corrected behavior. MIT."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
M001 = "e21d750e858aa005acfcf89ab14427bf45ada4b7"
M002 = "b920cece01459c446daf36ff6ff97dd7d41d903d"


def main(args):
    php = str(Path(args.php).resolve()) if Path(args.php).exists() else args.php
    environment = dict(os.environ)
    environment.pop("PICO_M003_BASELINE_CORE", None)
    with tempfile.TemporaryDirectory(prefix="pico-m003-baseline-") as temporary:
        cores = {}
        for label, commit in (("M001", M001), ("M002", M002)):
            core = Path(temporary) / (label + "-Pico.php")
            core.write_bytes(subprocess.check_output(["git", "show", commit + ":lib/Pico.php"], cwd=ROOT))
            cores[label] = core
        for label, core, options, expected_checks, expected_failures in (
                ("M001", cores["M001"], ["--pre-m002"], 10, 0),
                ("M002", cores["M002"], [], 12, 6),
                ("candidate", None, [], 12, 0)):
            run_environment = dict(environment)
            if core is not None:
                run_environment["PICO_M003_BASELINE_CORE"] = str(core)
            result = subprocess.run([php, "tests/m003-metadata.php"] + options, cwd=ROOT,
                                    env=run_environment, capture_output=True, text=True)
            failures = [line for line in result.stderr.splitlines() if line.startswith("FAIL ")]
            print(label + ":")
            print(result.stdout + result.stderr, end="")
            if expected_failures:
                expected = {"FAIL Formatted Date: " + value + suffix
                            for value in ("false", "0", "[]")
                            for suffix in (" with Date", " without Date")}
                observed = {line.split(" expected ", 1)[0] for line in failures}
                if result.returncode != 1 or len(failures) != expected_failures or observed != expected:
                    raise SystemExit("M002 did not reproduce exactly the six expected empty-value failures")
            elif result.returncode != 0 or failures or not result.stdout.startswith(
                    str(expected_checks) + " M003 metadata checks passed"):
                raise SystemExit(label + " metadata checks failed")
    print("PASS M003 before/after: M001 10 checks; exact M002 6 failures; candidate 12 checks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--php", default="php")
    main(parser.parse_args())
