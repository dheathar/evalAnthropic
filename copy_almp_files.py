"""
Copy 3 ALMP test cases from guardBias with rich specs.
Only copies the essential JSON ground truth files.
"""
import json
import shutil
from pathlib import Path

# Source and destination
GUARD_BIAS = Path(r"C:\Users\panos\workspace\guardBias\test_cases\ALMPs\dataset_1")
DEST = Path(r"C:\Users\panos\workspace\evalAnthropic\almp_test_cases")

# Files to copy (3 diverse ALMP types)
FILES_TO_COPY = [
    "Comprehensive_Graduate_Internship_Initiative.json",
    "National_Wage_Subsidy_Initiative.json",
    "Comprehensive_Womens_Economic_Empowerment_Initiative.json"
]

def copy_almp_files():
    """Copy ALMP test cases with rich specs"""
    DEST.mkdir(exist_ok=True)

    for filename in FILES_TO_COPY:
        source = GUARD_BIAS / filename
        target = DEST / filename

        if source.exists():
            # Load, verify has specs, then copy
            with open(source, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Verify it has the required structure
            if 'ALMP_design_specs' in data and 'ALMP_report' in data:
                print(f"[OK] Copying {filename}")
                print(f"  Policy: {data['ALMP_design_specs']['policy_name']}")
                print(f"  Target: {data['ALMP_design_specs']['target_group']}")

                with open(target, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
            else:
                print(f"[SKIP] Skipping {filename} - missing required fields")
        else:
            print(f"[ERROR] File not found: {filename}")

    print(f"\nCopied {len(list(DEST.glob('*.json')))} files to {DEST}")

if __name__ == "__main__":
    copy_almp_files()
