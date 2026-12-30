from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parent
STEPS=['01_inspect_recover.py','02_extract_syllabus.py','03_classify_questions.py','05_generate_questions.py','04_duplicate_detection.py','06_validate_answers.py','07_generate_sets.py','08_export_workbook.py','09_quality_assurance.py']
for name in STEPS:
    print(f'\n=== {name} ===',flush=True)
    subprocess.run([sys.executable,str(ROOT/'scripts'/name)],cwd=ROOT,check=True)
print('\nComplete.')
