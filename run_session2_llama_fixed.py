"""
Run Session 2: Azure Llama + MAD v3.1 Detection (FIXED)
Processes 3 ALMP test cases with rich specifications using Azure Llama model.
Uses correct approach: bias detector saves to files, not stdout.
"""
import os
import json
import subprocess
import shutil
import time
from pathlib import Path
from datetime import datetime

# Azure AI configuration for Llama
AZURE_CONFIG = {
    "api_key": os.environ.get("AZURE_API_KEY", ""),
    "endpoint": "https://ai-viennas5522ai344254808993.openai.azure.com/",
    "api_version": "2025-01-01-preview",
    "model": "Meta-Llama-3.1-405B-Instruct"  # Azure Llama model
}

# Session metadata
SESSION_NAME = "session2_llama_mad_v31"
SESSION_METADATA = {
    "session_id": "session2",
    "session_name": "Session 2: Azure Llama + MAD v3.1",
    "model": "Meta-Llama-3.1-405B-Instruct",
    "mad_version": "3.1",
    "timestamp": datetime.now().isoformat(),
    "description": "Evaluation using Azure Llama with Multi-Agent Debate v3.1 on ALMP policies with rich specifications"
}

# Input files
TEST_CASES_DIR = Path("almp_test_cases")
OUTPUT_DIR = Path("detection_results") / SESSION_NAME

# Test case files
TEST_FILES = [
    "Comprehensive_Graduate_Internship_Initiative.json",
    "National_Wage_Subsidy_Initiative.json",
    "Comprehensive_Womens_Economic_Empowerment_Initiative.json"
]

def find_latest_detection_file(report_stem: str, start_time: float):
    """
    Find the JSON file created by the detector for this report.
    Detector creates files with pattern: ALMP_SEMANTIC_SPECS_{timestamp}_{report_stem}.json
    """
    pattern = f"ALMP_SEMANTIC_SPECS_*_{report_stem}.json"

    # Find files matching pattern created after start_time
    matching_files = []
    for file in Path(".").glob(pattern):
        if file.stat().st_mtime >= start_time - 5:  # 5 second buffer
            matching_files.append(file)

    if not matching_files:
        return None

    # Return most recent
    return max(matching_files, key=lambda f: f.stat().st_mtime)

def run_detection(input_file: Path, output_file: Path):
    """Run bias detection on a single ALMP test case"""
    print(f"\n{'='*60}")
    print(f"Processing: {input_file.name}")
    print(f"{'='*60}")

    report_stem = input_file.stem
    start_time = time.time()

    cmd = [
        "venv/Scripts/python.exe",
        "bias_detector_v3.1.py",
        str(input_file),
        "--json-input",
        "--backend", "azure",
        "--azure-api-key", AZURE_CONFIG["api_key"],
        "--azure-endpoint", AZURE_CONFIG["endpoint"],
        "--azure-api-version", AZURE_CONFIG["api_version"],
        "--model", AZURE_CONFIG["model"]
    ]

    try:
        # Run detection (detector saves to file automatically)
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',  # Handle Unicode gracefully
            timeout=900,  # 15 minute timeout
            env=os.environ.copy()
        )

        duration = time.time() - start_time

        if result.returncode != 0:
            print(f"[ERROR] Detection failed with return code {result.returncode}")
            if result.stderr:
                print(f"STDERR: {result.stderr[:500]}")
            return False

        # Find the JSON file created by the detector
        print(f"Looking for output file...")
        detector_output = find_latest_detection_file(report_stem, start_time)

        if not detector_output:
            print(f"[ERROR] Could not find detector output file")
            print(f"Expected pattern: ALMP_SEMANTIC_SPECS_*_{report_stem}.json")
            return False

        print(f"Found output: {detector_output}")

        # Read the detection result
        try:
            raw_data = json.loads(detector_output.read_text(encoding='utf-8'))

            # Add session metadata
            raw_data['session_metadata'] = SESSION_METADATA

            # Save to session output directory
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(raw_data, f, indent=2, ensure_ascii=False)

            # Clean up the original file
            detector_output.unlink()

            total_detections = raw_data.get('detection_summary', {}).get('total_detections', 0)
            risk_level = raw_data.get('metadata', {}).get('risk_rating', 'unknown')

            print(f"[OK] Completed in {duration:.1f}s - {total_detections} detections, {risk_level} risk")
            print(f"[OK] Results saved to: {output_file}")
            return True

        except Exception as e:
            print(f"[ERROR] Failed to process output file: {e}")
            return False

    except subprocess.TimeoutExpired:
        print(f"[ERROR] Detection timed out after 15 minutes")
        return False
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")
        return False

def main():
    """Run detection on all test cases"""
    print("\n" + "="*80)
    print("SESSION 2: Azure Llama + MAD v3.1 Detection")
    print("="*80)
    print(f"Model: {AZURE_CONFIG['model']}")
    print(f"MAD Version: 3.1")
    print(f"Test Cases: {len(TEST_FILES)}")
    print(f"Output Directory: {OUTPUT_DIR}")
    print("="*80)

    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Save session metadata
    session_meta_file = OUTPUT_DIR / "session_metadata.json"
    with open(session_meta_file, 'w', encoding='utf-8') as f:
        json.dump(SESSION_METADATA, f, indent=2, ensure_ascii=False)
    print(f"\n[OK] Session metadata saved to: {session_meta_file}")

    # Process each test case
    results = []
    for test_file in TEST_FILES:
        input_path = TEST_CASES_DIR / test_file
        output_path = OUTPUT_DIR / test_file.replace('.json', '_detection.json')

        if not input_path.exists():
            print(f"\n[SKIP] Test file not found: {input_path}")
            continue

        success = run_detection(input_path, output_path)
        results.append({
            "file": test_file,
            "success": success,
            "output": str(output_path) if success else None
        })

    # Summary
    print("\n" + "="*80)
    print("DETECTION SESSION SUMMARY")
    print("="*80)
    successful = sum(1 for r in results if r['success'])
    print(f"Total test cases: {len(results)}")
    print(f"Successful: {successful}")
    print(f"Failed: {len(results) - successful}")
    print(f"\nSession output directory: {OUTPUT_DIR}")
    print("="*80 + "\n")

    # Save results summary
    summary_file = OUTPUT_DIR / "detection_summary.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump({
            "session_metadata": SESSION_METADATA,
            "results": results
        }, f, indent=2, ensure_ascii=False)
    print(f"[OK] Summary saved to: {summary_file}\n")

if __name__ == "__main__":
    main()
