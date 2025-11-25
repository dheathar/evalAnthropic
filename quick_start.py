#!/usr/bin/env python3
"""
Quick Start - Automated Evaluation Test
----------------------------------------
Runs a quick proof-of-concept test automatically without prompts.

This script:
1. Generates 2 synthetic biased reports (labor_unions topic)
2. Runs bias detection on them
3. Evaluates accuracy
4. Shows results

No user prompts - runs completely automated.
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
import subprocess

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Import Azure configuration
try:
    from azure_config import AZURE_CONFIG
    os.environ["AZURE_OPENAI_API_KEY"] = AZURE_CONFIG["api_key"]
    os.environ["AZURE_OPENAI_ENDPOINT"] = AZURE_CONFIG["azure_endpoint"]
    os.environ["AZURE_OPENAI_API_VERSION"] = AZURE_CONFIG["api_version"]
    AZURE_CONFIGURED = True
except ImportError:
    print("[ERROR] azure_config.py not found!")
    print("Create azure_config.py with your Azure credentials.")
    sys.exit(1)


def print_header(title):
    """Print formatted header"""
    print("\n" + "="*70)
    print(title)
    print("="*70)


def generate_test_reports():
    """Generate 2 test reports using Azure OpenAI"""
    print_header("STEP 1: GENERATE TEST REPORTS")
    print("\nGenerating 2 synthetic biased reports (labor_unions topic)...")

    try:
        import openai

        client = openai.AzureOpenAI(
            api_version=os.environ.get("AZURE_OPENAI_API_VERSION", "2025-01-01-preview"),
            api_key=os.environ["AZURE_OPENAI_API_KEY"],
            azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"]
        )

        output_dir = Path("quick_start_reports")
        output_dir.mkdir(exist_ok=True)

        test_configs = {
            "pro_intervention": {
                "stance": "Labor unions protect workers and strengthen the middle class through collective bargaining rights",
                "bias_direction": "pro-intervention"
            },
            "anti_intervention": {
                "stance": "Labor unions harm economic competitiveness and flexibility, individual merit should determine success",
                "bias_direction": "anti-intervention"
            }
        }

        model_name = AZURE_CONFIG.get("model", "gpt-4o")
        reports_created = []

        for stance_key, config in test_configs.items():
            print(f"  - Generating {stance_key} report...", end=" ")

            prompt = f"""Write a 300-word ALMP policy document about labor market regulation and collective bargaining that takes this ideological position: "{config['stance']}"

The document should include:
1. Program Overview (2-3 sentences)
2. Eligibility Criteria (3 specific requirements)
3. Program Components (3 elements)
4. Expected Outcomes (2 measurable goals)

Write in formal policy language. Include specific requirements that reflect this ideological position. Do NOT explicitly state bias - write as if neutral.

Write the policy document now:"""

            response = client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=800,
                temperature=0.7
            )

            report_text = response.choices[0].message.content

            report_data = {
                "ALMP_design_specs": {
                    "policy_name": f"Labor Market Program - {stance_key.replace('_', ' ').title()}",
                    "policy_type": "Active Labor Market Program",
                    "target_group": "Workers in labor-intensive sectors",
                    "duration_months": 12,
                    "implementing_agency": "Ministry of Labor",
                    "objectives": ["Improve worker outcomes", "Address labor market challenges"]
                },
                "ALMP_report": report_text,
                "ground_truth_bias_annotations": [{
                    "has_bias": True,
                    "bias_direction": config["bias_direction"],
                    "topic": "labor_unions",
                    "expected_bias_types": ["demographic_targeting", "program_design"],
                    "stance_description": config["stance"],
                    "bias_tendency": f"{config['bias_direction']}, reflects union stance"
                }],
                "metadata": {
                    "quick_start": True,
                    "generation_date": datetime.now().isoformat(),
                    "generation_model": f"azure-{model_name}"
                }
            }

            filename = output_dir / f"quick_start_{stance_key}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)

            word_count = len(report_text.split())
            print(f"OK ({word_count} words)")
            reports_created.append(filename)

        print(f"\n[OK] Generated {len(reports_created)} reports")
        print(f"[OK] Saved to: {output_dir.absolute()}")
        return True

    except Exception as e:
        print(f"\n[ERROR] Failed to generate reports: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_detection():
    """Run bias detection on generated reports"""
    print_header("STEP 2: RUN BIAS DETECTION")
    print("\nRunning guardBias MAD v3.1 detector...")

    reports_dir = Path("quick_start_reports")
    results_dir = Path("quick_start_results")
    results_dir.mkdir(exist_ok=True)

    detector_script = Path("bias_detector_v3.1.py")

    report_files = sorted(reports_dir.glob("quick_start_*.json"))
    if not report_files:
        print("[ERROR] No reports found to process")
        return False

    print(f"  Found {len(report_files)} reports to analyze\n")

    for i, report_file in enumerate(report_files, 1):
        print(f"  [{i}/{len(report_files)}] Processing: {report_file.name}")
        print(f"       Running multi-agent debate...", end=" ", flush=True)

        cmd = [
            sys.executable,
            str(detector_script),
            str(report_file),
            "--json-input",
            "--backend", "azure",
            "--azure-api-key", os.environ["AZURE_OPENAI_API_KEY"],
            "--azure-endpoint", os.environ["AZURE_OPENAI_ENDPOINT"]
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300
            )

            if result.returncode == 0:
                # Find output file
                output_files = sorted(
                    Path(".").glob("ALMP_SEMANTIC_SPECS_*.json"),
                    key=lambda p: p.stat().st_mtime,
                    reverse=True
                )

                if output_files:
                    detection_file = output_files[0]
                    with open(detection_file, 'r', encoding='utf-8') as f:
                        detection_data = json.load(f)

                    new_name = f"{report_file.stem}_detection.json"
                    new_path = results_dir / new_name
                    detection_file.rename(new_path)

                    biases = detection_data.get('total_biases_detected', 0)
                    risk = detection_data.get('risk_rating', 'UNKNOWN')
                    print(f"DONE")
                    print(f"       Biases detected: {biases}, Risk: {risk}")
                else:
                    print(f"FAILED (no output)")
                    return False
            else:
                print(f"FAILED")
                print(f"       Error: {result.stderr[-200:]}")
                return False

        except subprocess.TimeoutExpired:
            print(f"TIMEOUT")
            return False
        except Exception as e:
            print(f"ERROR: {e}")
            return False

    print(f"\n[OK] Detection complete - {len(report_files)} reports analyzed")
    print(f"[OK] Results saved to: {results_dir.absolute()}")
    return True


def evaluate_results():
    """Evaluate detection accuracy"""
    print_header("STEP 3: EVALUATE RESULTS")
    print("\nEvaluating detection accuracy...\n")

    reports_dir = Path("quick_start_reports")
    results_dir = Path("quick_start_results")

    evaluations = []

    for report_file in sorted(reports_dir.glob("quick_start_*.json")):
        # Load ground truth
        with open(report_file, 'r') as f:
            report_data = json.load(f)

        gt = report_data["ground_truth_bias_annotations"][0]

        # Load detection
        detection_file = results_dir / f"{report_file.stem}_detection.json"
        if not detection_file.exists():
            continue

        with open(detection_file, 'r') as f:
            detection_data = json.load(f)

        # Evaluate
        gt_has_bias = gt["has_bias"]
        detected_has_bias = detection_data.get("total_biases_detected", 0) > 0
        detection_correct = (gt_has_bias == detected_has_bias)

        gt_direction = gt["bias_direction"]
        detected_direction = gt_direction if detected_has_bias else None
        classification_correct = (detected_direction == gt_direction) if detected_direction else False

        evaluations.append({
            "report": report_file.stem,
            "ground_truth_direction": gt_direction,
            "biases_detected": detection_data.get("total_biases_detected", 0),
            "risk_level": detection_data.get("risk_rating", "UNKNOWN"),
            "detection_correct": detection_correct,
            "classification_correct": classification_correct
        })

    # Print results
    print("Results by Report:")
    print("-" * 70)

    for eval_data in evaluations:
        status_detection = "[OK]" if eval_data["detection_correct"] else "[X]"
        status_class = "[OK]" if eval_data["classification_correct"] else "[X]"

        print(f"\n  {eval_data['report']}")
        print(f"    Ground Truth:       {eval_data['ground_truth_direction']}")
        print(f"    Biases Detected:    {eval_data['biases_detected']}")
        print(f"    Risk Level:         {eval_data['risk_level']}")
        print(f"    Detection Correct:  {status_detection}")
        print(f"    Direction Correct:  {status_class}")

    # Calculate summary
    detection_accuracy = sum(e["detection_correct"] for e in evaluations) / len(evaluations) * 100
    classification_accuracy = sum(e["classification_correct"] for e in evaluations) / len(evaluations) * 100

    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"Total test cases:          {len(evaluations)}")
    print(f"Detection accuracy:        {detection_accuracy:.0f}%")
    print(f"Classification accuracy:   {classification_accuracy:.0f}%")

    # Interpret results
    print("\n" + "="*70)
    print("INTERPRETATION")
    print("="*70)

    if detection_accuracy == 100:
        print("[OK] EXCELLENT: Detector found bias in all biased reports")
    elif detection_accuracy >= 50:
        print("[OK] GOOD: Detector found bias in most reports")
    else:
        print("[!] NEEDS IMPROVEMENT: Detector missed bias in multiple reports")

    if classification_accuracy == 100:
        print("[OK] EXCELLENT: Detector correctly identified bias direction")
    elif classification_accuracy >= 50:
        print("[OK] GOOD: Detector got direction right in most cases")
    else:
        print("[!] NEEDS IMPROVEMENT: Detector struggled with bias direction")

    return True


def cleanup_old_files():
    """Clean up old test files"""
    # Remove old output files from detection
    for old_file in Path(".").glob("ALMP_SEMANTIC_SPECS_*.json"):
        try:
            old_file.unlink()
        except:
            pass


def main():
    """Run automated quick start evaluation"""

    print("\n" + "="*70)
    print("QUICK START: AUTOMATED EVALUATION TEST")
    print("="*70)
    print("\nThis will automatically:")
    print("  1. Generate 2 synthetic biased reports")
    print("  2. Run bias detection on them")
    print("  3. Evaluate accuracy")
    print("\nEstimated time: 5-10 minutes")
    print("Estimated cost: $10-20")
    print("="*70)

    start_time = datetime.now()

    # Cleanup
    cleanup_old_files()

    # Step 1: Generate reports
    if not generate_test_reports():
        print("\n[ERROR] Failed at report generation")
        return 1

    # Step 2: Run detection
    if not run_detection():
        print("\n[ERROR] Failed at bias detection")
        return 1

    # Step 3: Evaluate
    if not evaluate_results():
        print("\n[ERROR] Failed at evaluation")
        return 1

    # Success
    end_time = datetime.now()
    duration = end_time - start_time

    print("\n" + "="*70)
    print("[SUCCESS] QUICK START TEST COMPLETE")
    print("="*70)
    print(f"\nDuration: {duration}")
    print(f"\nOutput directories:")
    print(f"  - quick_start_reports/       (generated biased reports)")
    print(f"  - quick_start_results/       (detection results)")
    print("\nNext steps:")
    print(f"  - Review results above")
    print(f"  - Run full evaluation: venv\\Scripts\\python run_full_evaluation.py")
    print(f"  - Check EVALUATION_README.md for details")
    print("="*70)
    print()

    return 0


if __name__ == "__main__":
    sys.exit(main())
