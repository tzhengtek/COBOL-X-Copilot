import json
import builtins
from pathlib import Path
import subprocess
import pytest
from src.menu import Menu
from src.operations import Operations
from src.data import DataProgram


COBOL_EXECUTABLE    : str   = "./accountsystem"
COBOL_COMPILER      : str   = "cobc"
SERIALIZED_FILE     : str   = "tests/golden_master_file.json"
USE_CASES_FILE      : str   = "tests/use_case.json"
GOLDEN_MASTER_FILE  : str   = "tests/golden_master_file.json"

with open(GOLDEN_MASTER_FILE, "r", encoding="utf-8") as f:
    GOLDER_MASTER_CASES = json.load(f)

def run_python_app_with_inputs(inputs):
    """
    Simulate running the app with fake inputs for Golden Master tests.
    Captures all printed output while feeding predefined inputs.
    """
    data = DataProgram()
    ops = Operations(data)
    menu = Menu(ops)

    output = []
    input_iter = iter(inputs)

    # Fake input to feed test values
    def fake_input(prompt=""):
        if prompt:
            output.append(prompt)
        try:
            return next(input_iter)
        except StopIteration:
            raise EOFError("No more inputs provided.")

    # Capture printed output
    def fake_print(*args, **kwargs):
        output.append(" ".join(str(a) for a in args))

    # Backup real builtins
    original_input = builtins.input
    original_print = builtins.print

    builtins.input = fake_input
    builtins.print = fake_print

    try:
        running = True
        while running:
            menu.display()  # display menu normally
            try:
                choice = fake_input("Enter your choice (1-4): ")
                running = menu.process_choice(choice)  # now using real menu logic
            except ValueError:
                output.append("Invalid choice, please select 1-4.")
    finally:
        # Restore original builtins
        builtins.input = original_input
        builtins.print = original_print

    output.append("Exiting the program. Goodbye!")
    return output


@pytest.mark.parametrize("case", GOLDER_MASTER_CASES, ids=[c["name"] for c in GOLDER_MASTER_CASES])
def test_python_output_vs_cobol_golden_master(case):
    """
    For each test case, run the Python application simulation,
    load the corresponding COBOL golden master output, and compare them.
    """
    python_output = run_python_app_with_inputs(case["inputs"])
    expected_output = case["output"]

    python_output = [line.rstrip() for line in python_output]
    expected_output = [line.rstrip() for line in expected_output]

    assert python_output == expected_output, f"Output mismatch for case: {case['name']}"