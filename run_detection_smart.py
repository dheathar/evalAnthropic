#!/usr/bin/env python3
"""
Smart Detection Runner - Skips completed reports and auto-retries failures
"""

import json
import os
from pathlib import Path
from datetime import datetime
import time
import subprocess

from azure_config import AZURE_CONFIG

# Set environment variables
os.environ["AZURE_OPENAI_API_KEY"] = AZURE_CONFIG["api_key"]
os.environ["AZURE_OPENAI_ENDPOINT"] = AZURE_CONFIG["azure_endpoint"]
os.environ["AZURE_OPENAI_API_VERSION"] = AZURE_CONFIG["api_version"]

INPUT_DIR = Path("synthetic_reports_10")
OUTPUT_DIR = Path("detection_results_gpt4o")
OUTPUT_DIR.mkdir(exist_ok=True)

def is_completed(report_name: str) -> bool:
    """Check if detection for this report is already completed successfully"""
    output_file = OUTPUT_DIR / f"{report_name}_detection.json"
    if not output_file.exists():
        return False

    try:
        data = json.loads(output_file.read_text())
        # Check if it has valid detection_summary
        return 'detection_summary' in data
    except:
        return False

def run_detection(report_file: Path, attempt: int = 1) -> dict:
    """Run detection on a single report with retry"""

    report_name = report_file.stem
    output_file = OUTPUT_DIR / f"{report_name}_detection.json"

    print(f"\n[{report_name}] Attempt {attempt} - Starting MAD v3.1 detection...")
    start_time = time.time()

    cmd = [
        "venv/Scripts/python.exe",
        "bias_detector_v3.1.py",
        str(report_file),
        "--json-input",
        "--backend", "azure",
        "--azure-api-key", AZURE_CONFIG["api_key"],
        "--azure-endpoint", AZURE_CONFIG["azure_endpoint"],
        "--azure-api-version", AZURE_CONFIG["api_version"],
        "--model", AZURE_CONFIG["model"]
    ]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=600,
            env=os.environ.copy()
        )

        duration = time.time() - start_time

        if result.returncode != 0:
            print(f"  [ERROR] Failed with exit code {result.returncode}")
            if result.stderr:
                print(f"  Error: {result.stderr[:200]}")
            return {"status": "failed", "duration": duration}

        # Parse JSON from output
        lines = result.stdout.strip().split('\n')
        detection_result = None

        for i in range(len(lines) - 1, -1, -1):
            line = lines[i].strip()
            if line.startswith('{'):
                potential_json = '\n'.join(lines[i:])
                try:
                    detection_result = json.loads(potential_json)
                    if 'detection_summary' in detection_result:
                        break
                except json.JSONDecodeError:
                    continue

        if not detection_result:
            print(f"  [ERROR] Could not parse JSON output")
            return {"status": "parse_error", "duration": duration}

        # Save result
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(detection_result, f, indent=2)

        total_detections = detection_result.get('detection_summary', {}).get('total_detections', 0)
        risk_level = detection_result.get('metadata', {}).get('risk_rating', 'UNKNOWN')

        print(f"  [OK] Completed in {duration:.1f}s - {total_detections} detections, {risk_level} risk")

        return {
            "status": "success",
            "detections": total_detections,
            "risk_level": risk_level,
            "duration": duration
        }

    except subprocess.TimeoutExpired:
        print(f"  [TIMEOUT] Detection exceeded 600 seconds")
        return {"status": "timeout", "duration": 600}
    except Exception as e:
        print(f"  [ERROR] {e}")
        return {"status": "error", "error": str(e), "duration": time.time() - start_time}

def main():
    print("="*70)
    print("SMART MAD v3.1 DETECTION - GPT-4o")
    print("="*70)
    print(f"\nModel: {AZURE_CONFIG['model']}")
    print(f"Mode: Skip completed, auto-retry failures\n")

    # Get all reports
    all_reports = sorted(list(INPUT_DIR.glob("*.json")))

    # Check which are already completed
    pending_reports = [r for r in all_reports if not is_completed(r.stem)]
    completed_count = len(all_reports) - len(pending_reports)

    print(f"Total reports: {len(all_reports)}")
    print(f"Already completed: {completed_count}")
    print(f"Pending: {len(pending_reports)}")

    if not pending_reports:
        print("\n[OK] All reports already completed!")
        return

    print(f"\nProcessing {len(pending_reports)} pending reports...\n")

    start_time = datetime.now()
    results = []
    successful = 0
    failed = 0

    for i, report_file in enumerate(pending_reports, 1):
        print(f"\n{'='*70}")
        print(f"Progress: {i}/{len(pending_reports)} (Total: {completed_count + i}/{len(all_reports)})")
        print(f"{'='*70}")

        # Try up to 3 times
        result = None
        for attempt in range(1, 4):
            result = run_detection(report_file, attempt)

            if result['status'] == 'success':
                successful += 1
                break
            elif attempt < 3:
                wait_time = attempt * 10
                print(f"  Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                print(f"  [FAILED] Giving up after 3 attempts")
                failed += 1

        results.append({
            "report": report_file.stem,
            "result": result
        })

    # Summary
    end_time = datetime.now()
    duration = end_time - start_time
    total_successful = completed_count + successful

    print("\n" + "="*70)
    print("DETECTION COMPLETE")
    print("="*70)
    print(f"\nTotal reports: {len(all_reports)}")
    print(f"Successfully completed: {total_successful}/{len(all_reports)}")
    print(f"  - Previously completed: {completed_count}")
    print(f"  - Newly completed: {successful}")
    print(f"Failed: {failed}")
    print(f"Duration: {duration}")
    print(f"\nResults saved to: {OUTPUT_DIR}/")
    print("="*70)

    if total_successful == len(all_reports):
        print("\n[SUCCESS] All 10 reports completed! Ready for evaluation.")
    elif failed > 0:
        print(f"\n[PARTIAL] {failed} reports failed. Re-run this script to retry.")

if __name__ == "__main__":
    main()
