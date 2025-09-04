import json
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
COBOL_FOLDER = BASE_DIR / "cobol"
COBOL_EXECUTABLE = BASE_DIR / "accountsystem"
USE_CASE_FILE = BASE_DIR / "tests/use_case.json"
GOLDEN_MASTER_FILE = BASE_DIR / "tests/golden_master_file.json"

def compile_cobol_if_needed():
    if not COBOL_EXECUTABLE.exists():
        cob_files = [COBOL_FOLDER / "main.cob", COBOL_FOLDER / "operations.cob", COBOL_FOLDER / "data.cob"]
        compile_cmd = ["cobc", "-x"] + [str(f) for f in cob_files] + ["-o", str(COBOL_EXECUTABLE)]
        print("Compiling COBOL with:", " ".join(compile_cmd))
        subprocess.run(compile_cmd, check=True)
    else:
        print("COBOL executable already exists, skipping compilation.")

def load_use_cases():
    with open(USE_CASE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def run_cobol(inputs):
    input_str = "\n".join(inputs) + "\n"
    try:
        completed = subprocess.run(
            [str(COBOL_EXECUTABLE)],
            input=input_str.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True
        )
        return completed.stdout.decode("utf-8").splitlines()
    except subprocess.CalledProcessError as e:
        return e.stdout.decode("utf-8").splitlines() + ["ERROR"]

def generate_golden_master():
    compile_cobol_if_needed()
    use_cases = load_use_cases()
    results = []
    for case in use_cases:
        print(f"Running: {case['name']}")
        output = run_cobol(case["inputs"])
        results.append({"name": case["name"], "inputs": case["inputs"], "output": output})
    with open(GOLDEN_MASTER_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Golden master written to {GOLDEN_MASTER_FILE}")

if __name__ == "__main__":
    generate_golden_master()
