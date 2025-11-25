#!/usr/bin/env python3
"""
Run MAD v3.1 Bias Detection on All 10 Reports with GPT-4o - FIXED VERSION
--------------------------------------------------------------------------
Runs detection by calling detector directly with proper Azure credentials
"""

import json
import os
from pathlib import Path
from datetime import datetime
import time

# Set environment variables FIRST before any imports
from azure_config import AZURE_CONFIG

os.environ["AZURE_OPENAI_API_KEY"] = AZURE_CONFIG["api_key"]
os.environ["AZURE_OPENAI_ENDPOINT"] = AZURE_CONFIG["azure_endpoint"]
os.environ["AZURE_OPENAI_API_VERSION"] = AZURE_CONFIG["api_version"]

# Now we can import subprocess
import subprocess

# Directories
INPUT_DIR = Path("synthetic_reports_10")
OUTPUT_DIR = Path("detection_results_gpt4o")
OUTPUT_DIR.mkdir(exist_ok=True)

def run_detection_direct(report_file: Path) -> dict:
    """Run MAD v3.1 detection on a single report with explicit credentials"""

    report_name = report_file.stem
    output_file = OUTPUT_DIR / f"{report_name}_detection.json"

    print(f"\n[{report_name}] Starting MAD v3.1 detection...")
    start_time = time.time()

    # Build command with explicit Azure credentials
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
        # Run detection
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',  # Handle Unicode errors
            timeout=600,  # 10 minute timeout per report
            env=os.environ.copy()  # Pass environment variables
        )

        duration = time.time() - start_time

        if result.returncode != 0:
            print(f"  [ERROR] Detection failed with exit code {result.returncode}")
            if result.stderr:
                print(f"  STDERR: {result.stderr[:300]}")
            return {
                "status": "failed",
                "error": result.stderr if result.stderr else "Unknown error",
                "duration": duration
            }

        # The detector outputs JSON to stdout (after progress messages)
        # Look for the JSON block at the end
        detection_result = None

        # Try to find JSON starting from the end of output
        lines = result.stdout.strip().split('\n')

        # Look for a line that starts a JSON object
        for i in range(len(lines) - 1, -1, -1):
            line = lines[i].strip()
            if line.startswith('{'):
                # Try to parse from this line to the end
                potential_json = '\n'.join(lines[i:])
                try:
                    detection_result = json.loads(potential_json)
                    if 'detection_summary' in detection_result:
                        # Found the detection result JSON
                        break
                except json.JSONDecodeError:
                    # Not valid JSON, keep looking
                    continue

        if not detection_result:
            print(f"  [ERROR] Could not parse JSON output")
            print(f"  Last 500 chars: {result.stdout[-500:]}")
            return {
                "status": "parse_error",
                "raw_output": result.stdout[-2000:],
                "duration": duration
            }

        # Save detection result
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(detection_result, f, indent=2)

        # Extract key metrics
        total_detections = detection_result.get('detection_summary', {}).get('total_detections', 0)
        risk_level = detection_result.get('metadata', {}).get('risk_rating', 'UNKNOWN')

        print(f"  [OK] Completed in {duration:.1f}s")
        print(f"  Detections: {total_detections} | Risk: {risk_level}")

        return {
            "status": "success",
            "detections": total_detections,
            "risk_level": risk_level,
            "duration": duration,
            "output_file": str(output_file)
        }

    except subprocess.TimeoutExpired:
        print(f"  [ERROR] Detection timed out after 600 seconds")
        return {
            "status": "timeout",
            "duration": 600
        }
    except Exception as e:
        print(f"  [ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return {
            "status": "error",
            "error": str(e),
            "duration": time.time() - start_time
        }

def main():
    """Run detection on all reports"""

    print("="*70)
    print("MAD v3.1 BIAS DETECTION - GPT-4o (FIXED)")
    print("="*70)
    print(f"\nModel: {AZURE_CONFIG['model']}")
    print(f"Input: {INPUT_DIR}/")
    print(f"Output: {OUTPUT_DIR}/")

    # Get all report files
    report_files = sorted(list(INPUT_DIR.glob("*.json")))
    total_reports = len(report_files)

    print(f"\nTotal reports: {total_reports}")
    print(f"Estimated time: {total_reports * 5}-{total_reports * 10} minutes\n")

    start_time = datetime.now()

    # Run detection on each report
    results = []
    successful = 0
    failed = 0

    for i, report_file in enumerate(report_files, 1):
        print(f"\n{'='*70}")
        print(f"Progress: {i}/{total_reports}")
        print(f"{'='*70}")

        result = run_detection_direct(report_file)
        result['report_name'] = report_file.stem
        results.append(result)

        if result['status'] == 'success':
            successful += 1
        else:
            failed += 1

    # Save summary
    end_time = datetime.now()
    duration = end_time - start_time

    summary = {
        "model": AZURE_CONFIG["model"],
        "total_reports": total_reports,
        "successful": successful,
        "failed": failed,
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
        "duration_seconds": duration.total_seconds(),
        "results": results
    }

    summary_file = OUTPUT_DIR / "detection_summary_fixed.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)

    # Print summary
    print("\n" + "="*70)
    print("DETECTION COMPLETE")
    print("="*70)
    print(f"\nTotal: {total_reports}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Duration: {duration}")
    print(f"\nResults saved to: {OUTPUT_DIR}/")
    print(f"Summary: {summary_file}")
    print("="*70)

if __name__ == "__main__":
    main()
