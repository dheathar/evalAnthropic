#!/usr/bin/env python3
"""
Run MAD v3.1 Bias Detection on All 10 Reports with GPT-4o
----------------------------------------------------------
Systematically runs bias detection on all synthetic reports using GPT-4o
"""

import subprocess
import json
from pathlib import Path
from datetime import datetime
import time

# Directories
INPUT_DIR = Path("synthetic_reports_10")
OUTPUT_DIR = Path("detection_results_gpt4o")
OUTPUT_DIR.mkdir(exist_ok=True)

# Azure config
from azure_config import AZURE_CONFIG

def run_detection(report_file: Path) -> dict:
    """Run MAD v3.1 detection on a single report"""

    report_name = report_file.stem
    output_file = OUTPUT_DIR / f"{report_name}_detection.json"

    print(f"\n[{report_name}] Starting MAD v3.1 detection...")
    start_time = time.time()

    # Build command
    cmd = [
        "venv/Scripts/python.exe",
        "bias_detector_v3.1.py",
        str(report_file),
        "--json-input",
        "--backend", "azure",
        "--model", AZURE_CONFIG["model"]
    ]

    try:
        # Run detection
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout per report
        )

        if result.returncode != 0:
            print(f"  [ERROR] Detection failed with exit code {result.returncode}")
            print(f"  STDERR: {result.stderr[:200]}")
            return {
                "status": "failed",
                "error": result.stderr,
                "duration": time.time() - start_time
            }

        # Parse output - look for JSON result
        output_lines = result.stdout.strip().split('\n')

        # Find the JSON output (should be the last substantial block)
        detection_result = None
        for line in reversed(output_lines):
            line = line.strip()
            if line.startswith('{') and '"detection_summary"' in line:
                try:
                    detection_result = json.loads(line)
                    break
                except json.JSONDecodeError:
                    continue

        if not detection_result:
            # Try to parse the entire output as JSON
            try:
                detection_result = json.loads(result.stdout)
            except json.JSONDecodeError:
                print(f"  [WARNING] Could not parse detection output as JSON")
                print(f"  Saving raw output to {output_file}")
                detection_result = {
                    "raw_output": result.stdout,
                    "status": "parse_error"
                }

        # Save detection result
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(detection_result, f, indent=2)

        duration = time.time() - start_time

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
        return {
            "status": "error",
            "error": str(e),
            "duration": time.time() - start_time
        }

def main():
    """Run detection on all reports"""

    print("="*70)
    print("MAD v3.1 BIAS DETECTION - GPT-4o")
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

        result = run_detection(report_file)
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

    summary_file = OUTPUT_DIR / "detection_summary.json"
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
