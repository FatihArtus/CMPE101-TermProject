"""Tester for the CMPE 101 term project (Course Registration Simulator).

Usage: python3 tester.py path/to/main.py [cases_folder]

Runs the given main.py on every test case in the cases folder (default: the
"cases" folder next to this file) and compares what it prints with the expected
output, line by line. A test case is a folder that contains catalog.txt,
students.txt, commands.txt and expected_output.txt.

Every line must match exactly, including spaces. Only a missing newline at the
very end of the output is not counted as a difference.
"""
import subprocess
import sys
from pathlib import Path

TIME_LIMIT = 10  # seconds for one test case, as in the project description


def find_problem(main_py, case):
    """Run main.py on one case folder. Return what went wrong, or None if the output is correct."""
    # sys.executable is the same Python that runs this tester.
    command = [sys.executable, main_py, case / "catalog.txt", case / "students.txt", case / "commands.txt"]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=TIME_LIMIT)
    except subprocess.TimeoutExpired:
        return f"did not finish in {TIME_LIMIT} seconds"
    if result.returncode != 0:
        return "the program crashed:\n" + result.stderr.strip()
    expected = (case / "expected_output.txt").read_text().splitlines()
    actual = result.stdout.splitlines()
    # Compare the lines that both outputs have (zip stops at the shorter one).
    # A different number of lines is reported after the loop.
    for number, (expected_line, actual_line) in enumerate(zip(expected, actual), start=1):
        if expected_line != actual_line:
            # !r shows a line in quotes, so extra spaces are visible.
            return f"output line {number} should be {expected_line!r} but is {actual_line!r}"
    if len(actual) != len(expected):
        return f"the output should have {len(expected)} lines but has {len(actual)}"
    return None


if len(sys.argv) < 2:
    sys.exit(__doc__)  # no main.py given: print the usage text above and stop
main_py = sys.argv[1]
if len(sys.argv) > 2:
    cases_folder = Path(sys.argv[2])
else:
    cases_folder = Path(__file__).parent / "cases"

# A folder with a commands.txt is a test case. Anything else in the cases
# folder (like .DS_Store) is skipped.
cases = sorted(folder for folder in cases_folder.iterdir() if (folder / "commands.txt").exists())
passed = 0
for case in cases:
    problem = find_problem(main_py, case)
    if problem is None:
        passed += 1
        print("PASS", case.name)
    else:
        print("FAIL", case.name, "-", problem)
print(f"{passed}/{len(cases)} cases passed")
