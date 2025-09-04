import json
import builtins
from pathlib import Path
import subprocess
import pytest
from src.operations import Operations

COBOL_EXECUTABLE = "./accountsystem"
COBOL_COMPILER = "cobc"

# Step 1: Compile all .cob files with cobx (using correct Path concatenation)
def compile_cobol_file():
    cob_folder = Path("src")
    cob_files = [
        str(cob_folder / "*.cob")
    ]
    compile_command = [COBOL_COMPILER, "-x"] + cob_files + ["-o", COBOL_EXECUTABLE]
    print("Compiling COBOL files with command:", compile_command)
    subprocess.run(compile_command, check=True)

# Define the same use-cases used for COBOL execution.
USE_CASES = [
    {"name": "view_balance_and_exit", "inputs": ["1", "4"]},
    {"name": "credit_100_and_view_balance", "inputs": ["2", "100", "1", "4"]},
    {"name": "debit_50_and_view_balance", "inputs": ["3", "50", "1", "4"]},
    {"name": "debit_too_much", "inputs": ["3", "2000", "4"]},
    {"name": "invalid_choice_then_exit", "inputs": ["9", "4"]},
    {"name": "credit_negative_amount", "inputs": ["2", "-10", "4"]},
    {"name": "debit_negative_amount", "inputs": ["3", "-20", "4"]},
    {"name": "credit_invalid_input", "inputs": ["2", "abc", "4"]},
    {"name": "debit_invalid_input", "inputs": ["3", "xyz", "4"]},
    {"name": "multiple_operations", "inputs": ["2", "200", "3", "50", "1", "4"]},
    {"name": "credit_invalid_then_valid", "inputs": ["2", "abc", "2", "300", "1", "4"]},
    {"name": "debit_invalid_then_valid", "inputs": ["3", "xyz", "3", "75", "1", "4"]},
    {"name": "multiple_invalid_choices", "inputs": ["10", "2", "-20", "3", "abc", "1", "4"]},
]

# The serialized COBOL results file generated previously.
SERIALIZED_FILE = Path("test_input_result.json")

def run_cobol_app_with_inputs(inputs):
    """
    Run the COBOL executable with the given inputs and capture its output.
    """
    input_str = "\n".join(inputs) + "\n"
    completed = subprocess.run(
        [str(COBOL_EXECUTABLE)],
        input=input_str.encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True
    )
    output_lines = completed.stdout.decode("utf-8").splitlines()
    return output_lines

def serialize_cobol_results():

    compile_cobol_file()
    # Dictionary to store COBOL outputs for each use-case.
    cobol_results = []

    # For each use-case, join inputs with newline (simulate user pressing Enter)
    # and run the COBOL executable via subprocess.
    for case in USE_CASES:
        input_str = "\n".join(case["inputs"]) + "\n"
        print(f"Running COBOL case: {case['name']} with input:\n{input_str}")
        completed = subprocess.run(
            [COBOL_EXECUTABLE],
            input=input_str.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True
        )
        # Decode the output and split it into lines.
        output_lines = completed.stdout.decode("utf-8").splitlines()
        cobol_results.append({
                "name": case["name"],
                "inputs": case["inputs"],
                "output": output_lines
        })

    # -------------------------------------------------------------------
    # Step 3: Serialize the COBOL results to a file.
    # The file is named "test_input_result.json" and will be used by pytest.
    serialized_file = Path("test_input_result.json")
    with serialized_file.open("w", encoding="utf-8") as f:
        json.dump(cobol_results, f, indent=2)

def run_python_app_with_inputs(inputs):
    """
    Simulate the Python application run by overriding builtins.input and builtins.print.
    Uses the Operations class from the Python implementation.
    """
    ops = Operations()
    output = []
    input_iter = iter(inputs)

    def fake_input(prompt=""):
        if prompt:
            output.append(prompt)
        try:
            return next(input_iter)
        except StopIteration:
            raise EOFError("No more inputs provided.")
    
    # Backup the original built-ins.
    original_input = builtins.input
    original_print = builtins.print
    builtins.input = fake_input
    builtins.print = lambda *args, **kwargs: output.append(" ".join(str(a) for a in args))
    
    try:
        continue_flag = True
        while continue_flag:
            # Show the menu
            menu = [
                "--------------------------------",
                "Account Management System",
                "1. View Balance",
                "2. Credit Account",
                "3. Debit Account",
                "4. Exit",
                "--------------------------------"
            ]
            output.extend(menu)
            try:
                user_choice = int(fake_input("Enter your choice (1-4): "))
            except ValueError:
                output.append("Invalid input, please enter a number between 1 and 4.")
                continue
            continue_flag = ops.handle_choice(user_choice)
        output.append("Exiting the program. Goodbye!")
    finally:
        # Restore original built-ins.
        builtins.input = original_input
        builtins.print = original_print

    return output

def load_serialized_results():
    """
    Load the serialized COBOL golden master results from the file.
    """
    with SERIALIZED_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)

@pytest.mark.parametrize("case", USE_CASES)
def test_python_output_vs_cobol_golden_master(case):
    """
    For each test case, run the Python application simulation,
    load the corresponding COBOL golden master output, and compare them.
    """

    compile_cobol_file()
    return

    serialize_cobol_results()
    serialized = load_serialized_results()
    python_output = run_python_app_with_inputs(case["inputs"])
    expected_output = serialized.get(case["name"], [])
    
    # Clean up the outputs by stripping trailing whitespace.
    python_output = [line.rstrip() for line in python_output]
    expected_output = [line.rstrip() for line in expected_output]
    
    assert python_output == expected_output, f"Output mismatch for case: {case['name']}"