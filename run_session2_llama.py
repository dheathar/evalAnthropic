"""
Run Session 2: Azure Llama + MAD v3.1 Detection
Processes 3 ALMP test cases with rich specifications using Azure Llama model.
"""
import os
import json
import subprocess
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

def run_detection(input_file: Path, output_file: Path):
    """Run bias detection on a single ALMP test case"""
    print(f"\n{'='*60}")
    print(f"Processing: {input_file.name}")
    print(f"{'='*60}")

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
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=600,  # 10 minute timeout
            encoding='utf-8',
            errors='replace'
        )

        if result.returncode == 0:
            # Parse the JSON output from stdout
            output_lines = result.stdout.strip().split('\n')
            json_output = None

            # Find the JSON output (last JSON object in stdout)
            for line in reversed(output_lines):
                if line.strip().startswith('{'):
                    try:
                        json_output = json.loads(line)
                        break
                    except json.JSONDecodeError:
                        continue

            if json_output:
                # Add session metadata
                json_output['session_metadata'] = SESSION_METADATA

                # Save to output file
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(json_output, f, indent=2, ensure_ascii=False)

                print(f"[OK] Detection completed successfully")
                print(f"[OK] Results saved to: {output_file}")
                return True
            else:
                print(f"[ERROR] Could not parse JSON output")
                print(f"STDOUT: {result.stdout}")
                return False
        else:
            print(f"[ERROR] Detection failed with return code {result.returncode}")
            print(f"STDERR: {result.stderr}")
            return False

    except subprocess.TimeoutExpired:
        print(f"[ERROR] Detection timed out after 10 minutes")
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
