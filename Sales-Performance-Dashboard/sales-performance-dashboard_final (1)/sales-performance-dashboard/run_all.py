"""Run the whole pipeline in order:  python run_all.py"""
import subprocess, sys
from pathlib import Path
root = Path(__file__).resolve().parent
steps = ["src/01_generate_data.py", "src/02_clean_data.py", "src/03_build_database.py",
         "src/04_analysis.py", "tests/test_pipeline.py", "src/05_build_docs.py", "src/09_build_excel.py", "src/06_build_report.py", "src/08_make_oracle_inserts.py"]
for s in steps:
    print(f"\n===== {s} =====")
    r = subprocess.run([sys.executable, str(root / s)], cwd=root / "src" if s.startswith("src") else root)
    if r.returncode != 0:
        sys.exit(f"Step failed: {s}")
print("\nAll steps finished. Open reports/ and docs/ next.")
