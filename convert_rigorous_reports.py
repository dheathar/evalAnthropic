#!/usr/bin/env python3
"""
Convert Rigorous Reports to Detector-Compatible Format
-------------------------------------------------------
Converts {"report_text": "..."} to {"ALMP_report": "..."} format
"""

import json
from pathlib import Path

INPUT_DIR = Path("rigorous_reports")
OUTPUT_DIR = Path("rigorous_reports_converted")
OUTPUT_DIR.mkdir(exist_ok=True)

print("Converting rigorous reports to detector-compatible format...")

for report_file in INPUT_DIR.glob("*.json"):
    data = json.loads(report_file.read_text(encoding='utf-8'))

    # Convert to detector format
    converted = {
        "ALMP_design_specs": {
            "policy_name": data["metadata"]["topic"].replace("_", " ").title(),
            "policy_type": "Active Labor Market Program",
            "target_group": "Various groups",
            "duration_months": 12,
            "implementing_agency": "Ministry of Labor"
        },
        "ALMP_report": data["report_text"],
        "ground_truth_bias_annotations": data["ground_truth_annotations"]
    }

    output_file = OUTPUT_DIR / report_file.name
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(converted, f, indent=2, ensure_ascii=False)

    print(f"  [OK] {report_file.name}")

print(f"\nDone! Converted reports saved to {OUTPUT_DIR}/")
