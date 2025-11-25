#!/usr/bin/env python3
"""
Llama 3.3 70B Detection Runner - Pydantic-based
------------------------------------------------
Runs MAD v3.1 bias detection using Llama 3.3 70B Instruct from Azure AI
"""

import json
import os
from pathlib import Path
from datetime import datetime
import time
import subprocess
from typing import Optional
import shutil
from pydantic import BaseModel, Field, ValidationError

# Azure AI Configuration for Llama
LLAMA_CONFIG = {
    "api_version": "2024-05-01-preview",
    "api_key": os.environ.get("AZURE_API_KEY", ""),
    "azure_endpoint": "https://ai-vienna5522ai344254808993.services.ai.azure.com/models/chat/completions",
    "model": "Llama-3.3-70B-Instruct"
}

# Set environment variables
os.environ["AZURE_OPENAI_API_KEY"] = LLAMA_CONFIG["api_key"]
os.environ["AZURE_OPENAI_ENDPOINT"] = LLAMA_CONFIG["azure_endpoint"]
os.environ["AZURE_OPENAI_API_VERSION"] = LLAMA_CONFIG["api_version"]

INPUT_DIR = Path("synthetic_reports_10")
OUTPUT_DIR = Path("detection_results_llama")
OUTPUT_DIR.mkdir(exist_ok=True)

# Pydantic models matching the detector's output structure
class DetectionSummary(BaseModel):
    """Summary of detections"""
    total_detections: int = 0
    confidence_breakdown: dict = Field(default_factory=dict)
    agent_consensus_patterns: dict = Field(default_factory=dict)
    trigger_conditions_frequency: dict = Field(default_factory=dict)

class Metadata(BaseModel):
    """Detection metadata"""
    analysis_timestamp: str
    analysis_type: str
    version: str
    chunks_analyzed: int
    overall_bias_score: float
    risk_rating: str
    intentional_targeting_count: int = 0

class DetectionResult(BaseModel):
    """Complete detection result matching bias_detector_v3.1.py output"""
    metadata: Metadata
    detection_summary: DetectionSummary
    specifications_used: Optional[dict] = None
    stakeholder_summary: Optional[dict] = None
    executive_summary: dict
    detailed_findings: dict
    section_analysis: list
    recommendations: list
    gui_metadata: Optional[dict] = None

def find_latest_detection_file(report_stem: str, start_time: float) -> Optional[Path]:
    """
    Find the JSON file created by the detector for this report.
    Detector creates files with pattern: ALMP_SEMANTIC_SPECS_{timestamp}_{report_stem}.json
    """
    pattern = f"ALMP_SEMANTIC_SPECS_*_{report_stem}.json"

    matching_files = []
    for file in Path(".").glob(pattern):
        if file.stat().st_mtime >= start_time - 5:
            matching_files.append(file)

    if not matching_files:
        return None

    return max(matching_files, key=lambda f: f.stat().st_mtime)

def is_completed(report_name: str) -> bool:
    """Check if detection for this report is already completed successfully"""
    output_file = OUTPUT_DIR / f"{report_name}_detection.json"
    if not output_file.exists():
        return False

    try:
        data = json.loads(output_file.read_text(encoding='utf-8'))
        DetectionResult(**data)
        return True
    except (json.JSONDecodeError, ValidationError):
        return False

def run_detection(report_file: Path, attempt: int = 1) -> dict:
    """Run detection on a single report with Pydantic validation"""

    report_name = report_file.stem
    output_file = OUTPUT_DIR / f"{report_name}_detection.json"

    print(f"\n[{report_name}] Attempt {attempt} - Starting MAD v3.1 detection with Llama...")
    start_time = time.time()

    cmd = [
        "venv/Scripts/python.exe",
        "bias_detector_v3.1.py",
        str(report_file),
        "--json-input",
        "--backend", "azure",
        "--azure-api-key", LLAMA_CONFIG["api_key"],
        "--azure-endpoint", LLAMA_CONFIG["azure_endpoint"],
        "--azure-api-version", LLAMA_CONFIG["api_version"],
        "--model", LLAMA_CONFIG["model"]
    ]

    try:
        # Run detection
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

        # Find the JSON file created by the detector
        print(f"  Looking for output file...")
        detector_output = find_latest_detection_file(report_name, start_time)

        if not detector_output:
            print(f"  [ERROR] Could not find detector output file")
            print(f"  Expected pattern: ALMP_SEMANTIC_SPECS_*_{report_name}.json")
            return {"status": "file_not_found", "duration": duration}

        print(f"  Found output: {detector_output}")

        # Read and validate with Pydantic
        try:
            raw_data = json.loads(detector_output.read_text(encoding='utf-8'))
            detection_result = DetectionResult(**raw_data)

            # Validation successful - copy to output directory
            shutil.copy2(detector_output, output_file)

            # Clean up the original file
            detector_output.unlink()

            total_detections = detection_result.detection_summary.total_detections
            risk_level = detection_result.metadata.risk_rating

            print(f"  [OK] Completed in {duration:.1f}s - {total_detections} detections, {risk_level} risk")
            print(f"  Saved to: {output_file}")

            return {
                "status": "success",
                "detections": total_detections,
                "risk_level": risk_level,
                "duration": duration
            }

        except ValidationError as e:
            print(f"  [ERROR] Pydantic validation failed")
            print(f"  Validation errors: {e.error_count()} errors")
            for error in e.errors()[:3]:  # Show first 3 errors
                print(f"    - {error['loc']}: {error['msg']}")
            return {"status": "validation_error", "duration": duration}

    except subprocess.TimeoutExpired:
        print(f"  [TIMEOUT] Detection exceeded 600 seconds")
        return {"status": "timeout", "duration": 600}
    except Exception as e:
        print(f"  [ERROR] {e}")
        return {"status": "error", "error": str(e), "duration": time.time() - start_time}

def main():
    print("="*70)
    print("LLAMA 3.3 70B MAD v3.1 DETECTION")
    print("="*70)
    print(f"\nModel: {LLAMA_CONFIG['model']}")
    print(f"Endpoint: Azure AI")
    print(f"Mode: Skip completed, auto-retry, Pydantic validation\n")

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
